import heapq

from collections import defaultdict
from datetime import datetime, timedelta
from itertools import count

from models.journey import Journey
from models.journey_leg import JourneyLeg


class RouteFinder:

    def __init__(self, database):

        self.db = database

    # Получение доступных поездок между станциями
    def load_connections(self, selected_date):

        query = """
            SELECT
                trips.id AS trip_id,
                trains.number AS train_number,
                trains.train_type,

                start_station.id AS from_id,
                start_station.name AS from_name,

                end_station.id AS to_id,
                end_station.name AS to_name,

                trips.trip_date,
                start_stop.departure_time,
                end_stop.arrival_time

            FROM trips

            JOIN trains
                ON trips.train_id = trains.id

            JOIN trip_stops AS start_stop
                ON start_stop.trip_id = trips.id

            JOIN trip_stops AS end_stop
                ON end_stop.trip_id = trips.id

            JOIN stations AS start_station
                ON start_stop.station_id = start_station.id

            JOIN stations AS end_station
                ON end_stop.station_id = end_station.id

            WHERE trips.trip_date = ?

            AND start_stop.stop_order < end_stop.stop_order

            AND start_stop.departure_time IS NOT NULL

            AND end_stop.arrival_time IS NOT NULL

            ORDER BY start_stop.departure_time
        """

        with self.db.connect() as connection:

            rows = connection.execute(
                query,
                (selected_date.isoformat(),)
            ).fetchall()

        connections = defaultdict(list)

        for row in rows:

            departure = datetime.fromisoformat(
                f"{row['trip_date']} "
                f"{row['departure_time']}"
            )

            arrival = datetime.fromisoformat(
                f"{row['trip_date']} "
                f"{row['arrival_time']}"
            )

            if arrival < departure:

                arrival += timedelta(days=1)

            leg = JourneyLeg(
                leg_type="train",
                from_station=row["from_name"],
                to_station=row["to_name"],
                departure_time=departure,
                arrival_time=arrival,
                train_number=row["train_number"],
                train_type=row["train_type"]
            )

            connections[row["from_id"]].append(
                (
                    row["to_id"],
                    row["trip_id"],
                    leg
                )
            )

        return connections

    # Получение правил пересадок
    def load_transfers(self):

        query = """
            SELECT
                transfers.from_station_id,
                transfers.to_station_id,

                start_station.name AS from_name,
                end_station.name AS to_name,

                transfers.travel_minutes,
                transfers.buffer_minutes

            FROM transfers

            JOIN stations AS start_station
                ON transfers.from_station_id =
                   start_station.id

            JOIN stations AS end_station
                ON transfers.to_station_id =
                   end_station.id
        """

        with self.db.connect() as connection:

            rows = connection.execute(
                query
            ).fetchall()

        transfers = defaultdict(list)

        for row in rows:

            transfers[
                row["from_station_id"]
            ].append(row)

        return transfers

    # Получение ID станции по названию
    def get_station_id(self, station_name):

        for station in self.db.get_stations():

            if (
                station["name"].casefold()
                == station_name.strip().casefold()
            ):

                return station["id"]

        return None

    # Поиск оптимального маршрута
    def find_route(
        self,
        departure_station,
        arrival_station,
        start_time,
        criterion="earliest"
    ):

        start_id = self.get_station_id(
            departure_station
        )

        end_id = self.get_station_id(
            arrival_station
        )

        if start_id is None or end_id is None:

            return None

        if start_id == end_id:

            return None

        connections = self.load_connections(
            start_time.date()
        )

        transfers = self.load_transfers()

        queue = []

        counter = count()

        best = {}

        def push_state(
            station_id,
            ready_time,
            arrival_time,
            legs,
            train_count,
            last_trip
        ):

            if criterion == "transfers":

                priority = (
                    train_count,
                    arrival_time
                )

            else:

                priority = (
                    arrival_time,
                    train_count
                )

            heapq.heappush(
                queue,
                (
                    priority,
                    next(counter),
                    station_id,
                    ready_time,
                    arrival_time,
                    legs,
                    train_count,
                    last_trip
                )
            )

        push_state(
            start_id,
            start_time,
            start_time,
            [],
            0,
            None
        )

        while queue:

            (
                priority,
                _,
                station_id,
                ready_time,
                arrival_time,
                legs,
                train_count,
                last_trip
            ) = heapq.heappop(queue)

            if station_id == end_id and train_count > 0:

                return Journey(legs)

            state = (
                station_id,
                train_count,
                last_trip
            )

            if (
                state in best
                and best[state] <= ready_time
            ):

                continue

            best[state] = ready_time

            # Ограничиваем число поездов
            if train_count >= 5:

                continue

            # Возможные станции посадки:
            # текущая станция и другие вокзалы
            if train_count == 0:

                boarding_options = [
                    (
                        station_id,
                        ready_time,
                        legs
                    )
                ]

            else:

                same_station_buffer = 15

                for transfer in transfers[station_id]:

                    if (
                        transfer["to_station_id"]
                        == station_id
                    ):

                        same_station_buffer = (
                            transfer["travel_minutes"]
                            + transfer["buffer_minutes"]
                        )

                boarding_options = [
                    (
                        station_id,
                        ready_time + timedelta(
                            minutes=same_station_buffer
                        ),
                        legs
                    )
                ]

                # Переезд на другой вокзал
                for transfer in transfers[station_id]:

                    target_id = transfer[
                        "to_station_id"
                    ]

                    if target_id == station_id:

                        continue

                    transfer_arrival = (
                        ready_time
                        + timedelta(
                            minutes=transfer[
                                "travel_minutes"
                            ]
                        )
                    )

                    boarding_time = (
                        transfer_arrival
                        + timedelta(
                            minutes=transfer[
                                "buffer_minutes"
                            ]
                        )
                    )

                    transfer_leg = JourneyLeg(
                        leg_type="transfer",
                        from_station=transfer["from_name"],
                        to_station=transfer["to_name"],
                        departure_time=ready_time,
                        arrival_time=transfer_arrival
                    )

                    boarding_options.append(
                        (
                            target_id,
                            boarding_time,
                            legs + [transfer_leg]
                        )
                    )

            # Проверяем доступные поезда
            for boarding_id, boarding_time, path in boarding_options:

                for destination_id, trip_id, leg in connections[boarding_id]:

                    if trip_id == last_trip:

                        continue

                    if leg.departure_time < boarding_time:

                        continue

                    new_legs = path.copy()

                    # Добавляем ожидание поезда
                    if new_legs:

                        previous_arrival = (
                            new_legs[-1].arrival_time
                        )

                        if leg.departure_time > previous_arrival:

                            waiting_leg = JourneyLeg(
                                leg_type="waiting",
                                from_station=leg.from_station,
                                to_station=leg.from_station,
                                departure_time=previous_arrival,
                                arrival_time=leg.departure_time
                            )

                            new_legs.append(waiting_leg)

                    new_legs.append(leg)

                    push_state(
                        destination_id,
                        leg.arrival_time,
                        leg.arrival_time,
                        new_legs,
                        train_count + 1,
                        trip_id
                    )

        return None