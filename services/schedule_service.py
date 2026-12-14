from datetime import datetime, date, timedelta

from database.database import Database
from models.departure import Departure


class ScheduleService:

    def __init__(self, database: Database):

        self.db = database

    def get_departures(self, station_name, selected_date=None):

        # Если дата не указана, используем сегодняшний день
        if selected_date is None:
            selected_date = date.today()

        query = """
            SELECT
                trains.number AS train_number,
                trains.train_type,
                routes.name AS route_name,
                trips.trip_date,
                trip_stops.departure_time,

                (
                    SELECT last_stop.arrival_time
                    FROM trip_stops AS last_stop

                    WHERE last_stop.trip_id = trips.id
                    AND last_stop.arrival_time IS NOT NULL

                    ORDER BY last_stop.stop_order DESC

                    LIMIT 1

                ) AS arrival_time

            FROM trip_stops

            JOIN trips
                ON trip_stops.trip_id = trips.id

            JOIN trains
                ON trips.train_id = trains.id

            JOIN routes
                ON trips.route_id = routes.id

            JOIN stations
                ON trip_stops.station_id = stations.id

            WHERE stations.name = ?

            AND trips.trip_date = ?

            AND trip_stops.departure_time IS NOT NULL

            ORDER BY trip_stops.departure_time
        """

        with self.db.connect() as connection:

            rows = connection.execute(
                query,
                (station_name, selected_date.isoformat())
            ).fetchall()

        departures = []

        for row in rows:

            departure_time = datetime.fromisoformat(
                f"{row['trip_date']} "
                f"{row['departure_time']}"
            )

            arrival_time = datetime.fromisoformat(
                f"{row['trip_date']} "
                f"{row['arrival_time']}"
            )

            # Учитываем прибытие после полуночи
            if arrival_time < departure_time:

                arrival_time += timedelta(days=1)

            departure = Departure(
                train_number=row["train_number"],
                train_type=row["train_type"],
                route_name=row["route_name"],
                departure_time=departure_time,
                arrival_time=arrival_time
            )

            departures.append(departure)

        return departures

    def split_departures(self, departures):

        now = datetime.now()

        upcoming = []
        past = []

        for departure in departures:

            if departure.has_departed(now):

                past.append(departure)

            else:

                upcoming.append(departure)

        # Ближайшие отправления сверху
        upcoming.sort(
            key=lambda item: item.departure_time
        )

        # Недавно отправившиеся сверху
        past.sort(
            key=lambda item: item.departure_time,
            reverse=True
        )

        return upcoming, past