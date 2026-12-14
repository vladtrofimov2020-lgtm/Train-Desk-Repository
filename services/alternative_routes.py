from datetime import timedelta

from models.journey import Journey
from models.journey_leg import JourneyLeg
from services.route_finder import RouteFinder


class AlternativeRoutes:

    def __init__(self, database):

        self.db = database
        self.finder = RouteFinder(database)

    # Уникальный идентификатор маршрута
    @staticmethod
    def get_signature(journey):

        return tuple(
            (
                leg.leg_type,
                leg.train_number,
                leg.from_station,
                leg.to_station,
                leg.departure_time,
                leg.arrival_time
            )
            for leg in journey.legs
        )

    # Минимальное свободное время после запаса на посадку
    def get_transfer_slack(self, journey):

        transfers = self.finder.load_transfers()
        stations = {
            row["name"]: row["id"]
            for row in self.db.get_stations()
        }

        train_positions = [
            i for i, leg in enumerate(journey.legs)
            if leg.leg_type == "train"
        ]

        if len(train_positions) < 2:
            return float("inf")

        margins = []

        for first, second in zip(
            train_positions,
            train_positions[1:]
        ):

            previous = journey.legs[first]
            following = journey.legs[second]

            from_id = stations[previous.to_station]
            to_id = stations[following.from_station]

            required = 15

            for rule in transfers[from_id]:

                if rule["to_station_id"] == to_id:

                    required = (
                        rule["travel_minutes"]
                        + rule["buffer_minutes"]
                    )

                    break

            gap = (
                following.departure_time
                - previous.arrival_time
            ).total_seconds() / 60

            margins.append(gap - required)

        return min(margins)

    # Поиск возможных вариантов поездки
    def find_routes(
        self,
        departure_station,
        arrival_station,
        start_time,
        limit=5,
        criterion="earliest"
    ):

        if limit <= 0:
            return []

        start_id = self.finder.get_station_id(
            departure_station
        )

        end_id = self.finder.get_station_id(
            arrival_station
        )

        if (
            start_id is None
            or end_id is None
            or start_id == end_id
        ):

            return []

        connections = self.finder.load_connections(
            start_time.date()
        )

        transfers = self.finder.load_transfers()

        results = []
        signatures = set()

        # Сохранение найденного маршрута
        def add_result(legs):

            journey = Journey(legs)

            signature = self.get_signature(journey)

            if signature not in signatures:

                signatures.add(signature)
                results.append(journey)

        # Перебор доступных поездок
        def search(
            station_id,
            ready_time,
            legs,
            train_count,
            used_trips
        ):

            if station_id == end_id and train_count > 0:

                add_result(legs)
                return

            # Максимум пять поездов за одну поездку
            if train_count >= 5:
                return

            boarding_options = []

            # Первоначальная посадка
            if train_count == 0:

                boarding_options.append(
                    (station_id, ready_time, legs)
                )

            else:

                # Пересадка на той же станции
                buffer_minutes = 15

                for transfer in transfers[station_id]:

                    if transfer["to_station_id"] == station_id:

                        buffer_minutes = (
                            transfer["travel_minutes"]
                            + transfer["buffer_minutes"]
                        )

                boarding_options.append(
                    (
                        station_id,
                        ready_time + timedelta(
                            minutes=buffer_minutes
                        ),
                        legs
                    )
                )

                # Пересадки между разными вокзалами
                for transfer in transfers[station_id]:

                    target_id = transfer["to_station_id"]

                    if target_id == station_id:
                        continue

                    transfer_arrival = (
                        ready_time
                        + timedelta(
                            minutes=transfer["travel_minutes"]
                        )
                    )

                    boarding_time = (
                        transfer_arrival
                        + timedelta(
                            minutes=transfer["buffer_minutes"]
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

            # Перебираем доступные поезда
            for boarding_id, boarding_time, path in boarding_options:

                for destination_id, trip_id, leg in connections[boarding_id]:

                    if trip_id in used_trips:
                        continue

                    if leg.departure_time < boarding_time:
                        continue

                    new_legs = path.copy()

                    # Добавление времени ожидания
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

                    search(
                        destination_id,
                        leg.arrival_time,
                        new_legs,
                        train_count + 1,
                        used_trips | {trip_id}
                    )

        # Запуск поиска
        search(
            start_id,
            start_time,
            [],
            0,
            set()
        )

        # Сортировка по выбранному критерию
        if criterion == "transfers":

            results.sort(
                key=lambda journey: (
                    journey.transfer_count,
                    journey.arrival_time
                )
            )

        elif criterion == "duration":

            results.sort(
                key=lambda journey: (
                    journey.duration_minutes,
                    journey.arrival_time
                )
            )

        elif criterion == "comfort":

            results.sort(
                key=lambda journey: (
                    -self.get_transfer_slack(journey),
                    journey.arrival_time,
                    journey.transfer_count
                )
            )

        else:

            results.sort(
                key=lambda journey: (
                    journey.arrival_time,
                    journey.transfer_count
                )
            )

        return results[:limit]