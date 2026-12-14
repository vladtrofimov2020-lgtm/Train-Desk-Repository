from datetime import date, time


class TimetableAdminService:

    def __init__(self, database):

        self.db = database

    # Получение списка станций
    def get_stations(self):

        return self.db.get_stations()

    # Получение списка поездов
    def get_trains(self):

        with self.db.connect() as connection:

            return connection.execute("""
                SELECT id, number, train_type
                FROM trains
                ORDER BY number
            """).fetchall()

    # Получение списка маршрутов
    def get_routes(self):

        with self.db.connect() as connection:

            return connection.execute("""
                SELECT
                    routes.id,
                    routes.name,
                    COUNT(route_stops.station_id) AS stop_count

                FROM routes

                LEFT JOIN route_stops
                    ON route_stops.route_id = routes.id

                GROUP BY routes.id, routes.name

                ORDER BY routes.name
            """).fetchall()

    # Получение остановок маршрута
    def get_route_stops(self, route_id):

        with self.db.connect() as connection:

            return connection.execute("""
                SELECT
                    stations.id,
                    stations.name,
                    route_stops.stop_order

                FROM route_stops

                JOIN stations
                    ON route_stops.station_id = stations.id

                WHERE route_stops.route_id = ?

                ORDER BY route_stops.stop_order
            """, (route_id,)).fetchall()

    # Создание маршрута
    def add_route(self, name, station_ids):

        name = name.strip()

        if not name:

            raise ValueError(
                "Введите название маршрута."
            )

        if len(station_ids) < 2:

            raise ValueError(
                "Маршрут должен содержать "
                "минимум две станции."
            )

        if len(station_ids) != len(set(station_ids)):

            raise ValueError(
                "Станции маршрута не должны повторяться."
            )

        with self.db.connect() as connection:

            existing = connection.execute("""
                SELECT id
                FROM routes
                WHERE name = ?
            """, (name,)).fetchone()

            if existing is not None:

                raise ValueError(
                    "Маршрут с таким названием уже существует."
                )

            cursor = connection.execute("""
                INSERT INTO routes (name)
                VALUES (?)
            """, (name,))

            route_id = cursor.lastrowid

            for order, station_id in enumerate(
                station_ids,
                start=1
            ):

                connection.execute("""
                    INSERT INTO route_stops
                    (
                        route_id,
                        station_id,
                        stop_order
                    )
                    VALUES (?, ?, ?)
                """, (
                    route_id,
                    station_id,
                    order
                ))

        return route_id

    # Удаление маршрута
    def delete_route(self, route_id):

        with self.db.connect() as connection:

            count = connection.execute("""
                SELECT COUNT(*)
                FROM trips
                WHERE route_id = ?
            """, (route_id,)).fetchone()[0]

            if count > 0:

                raise ValueError(
                    "Нельзя удалить маршрут, "
                    "для которого существуют рейсы."
                )

            connection.execute("""
                DELETE FROM route_stops
                WHERE route_id = ?
            """, (route_id,))

            connection.execute("""
                DELETE FROM routes
                WHERE id = ?
            """, (route_id,))

    # Получение списка рейсов
    def get_trips(self, selected_date):

        with self.db.connect() as connection:

            return connection.execute("""
                SELECT
                    trips.id,
                    trains.number,
                    routes.name,
                    trips.trip_date

                FROM trips

                JOIN trains
                    ON trips.train_id = trains.id

                JOIN routes
                    ON trips.route_id = routes.id

                WHERE trips.trip_date = ?

                ORDER BY trains.number
            """, (
                selected_date.isoformat(),
            )).fetchall()

    # Получение расписания рейса
    def get_trip_stops(self, trip_id):

        with self.db.connect() as connection:

            return connection.execute("""
                SELECT
                    stations.name,
                    trip_stops.arrival_time,
                    trip_stops.departure_time

                FROM trip_stops

                JOIN stations
                    ON trip_stops.station_id = stations.id

                WHERE trip_stops.trip_id = ?

                ORDER BY trip_stops.stop_order
            """, (trip_id,)).fetchall()

    # Проверка расписания
    def validate_times(self, stops):

        if len(stops) < 2:

            raise ValueError(
                "Необходимо минимум две остановки."
            )

        if stops[0][1] is not None:

            raise ValueError(
                "У первой станции не должно быть "
                "времени прибытия."
            )

        if stops[-1][2] is not None:

            raise ValueError(
                "У конечной станции не должно быть "
                "времени отправления."
            )

        previous_time = None

        for index, stop in enumerate(stops):

            station_id, arrival, departure = stop

            if index > 0 and arrival is None:

                raise ValueError(
                    "Укажите время прибытия."
                )

            if index < len(stops) - 1 and departure is None:

                raise ValueError(
                    "Укажите время отправления."
                )

            for value in (arrival, departure):

                if value is None:

                    continue

                try:

                    current_time = time.fromisoformat(value)

                except ValueError:

                    raise ValueError(
                        "Используйте формат времени ЧЧ:ММ."
                    )

                if (
                    previous_time is not None
                    and current_time < previous_time
                ):

                    raise ValueError(
                        "Нарушена последовательность времени. "
                        "Ночные рейсы пока не поддерживаются."
                    )

                previous_time = current_time

    # Создание рейса
    def add_trip(
        self,
        train_id,
        route_id,
        selected_date,
        stops
    ):

        if selected_date < date.today():

            raise ValueError(
                "Нельзя добавить рейс на прошедшую дату."
            )

        self.validate_times(stops)

        with self.db.connect() as connection:

            route_stations = connection.execute("""
                SELECT station_id
                FROM route_stops
                WHERE route_id = ?
                ORDER BY stop_order
            """, (route_id,)).fetchall()

            expected_ids = [
                row["station_id"]
                for row in route_stations
            ]

            actual_ids = [
                stop[0]
                for stop in stops
            ]

            if actual_ids != expected_ids:

                raise ValueError(
                    "Остановки рейса не соответствуют маршруту."
                )

            existing = connection.execute("""
                SELECT id
                FROM trips
                WHERE train_id = ?
                AND route_id = ?
                AND trip_date = ?
            """, (
                train_id,
                route_id,
                selected_date.isoformat()
            )).fetchone()

            if existing is not None:

                raise ValueError(
                    "Такой рейс уже существует."
                )

            cursor = connection.execute("""
                INSERT INTO trips
                (
                    train_id,
                    route_id,
                    trip_date
                )
                VALUES (?, ?, ?)
            """, (
                train_id,
                route_id,
                selected_date.isoformat()
            ))

            trip_id = cursor.lastrowid

            for order, stop in enumerate(
                stops,
                start=1
            ):

                station_id, arrival, departure = stop

                connection.execute("""
                    INSERT INTO trip_stops
                    (
                        trip_id,
                        station_id,
                        stop_order,
                        arrival_time,
                        departure_time
                    )
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    trip_id,
                    station_id,
                    order,
                    arrival,
                    departure
                ))

        return trip_id

    # Удаление рейса
    def delete_trip(self, trip_id):

        with self.db.connect() as connection:

            connection.execute("""
                DELETE FROM trip_stops
                WHERE trip_id = ?
            """, (trip_id,))

            connection.execute("""
                DELETE FROM trips
                WHERE id = ?
            """, (trip_id,))

    # Получение правил пересадок
    def get_transfers(self):

        with self.db.connect() as connection:

            return connection.execute("""
                SELECT
                    transfers.id,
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

                ORDER BY from_name, to_name
            """).fetchall()

    # Добавление или обновление пересадки
    def save_transfer(
        self,
        from_id,
        to_id,
        travel_minutes,
        buffer_minutes
    ):

        if travel_minutes < 0 or buffer_minutes < 0:

            raise ValueError(
                "Время не может быть отрицательным."
            )

        with self.db.connect() as connection:

            connection.execute("""
                INSERT INTO transfers
                (
                    from_station_id,
                    to_station_id,
                    travel_minutes,
                    buffer_minutes
                )

                VALUES (?, ?, ?, ?)

                ON CONFLICT(
                    from_station_id,
                    to_station_id
                )

                DO UPDATE SET

                    travel_minutes = excluded.travel_minutes,
                    buffer_minutes = excluded.buffer_minutes
            """, (
                from_id,
                to_id,
                travel_minutes,
                buffer_minutes
            ))

    # Удаление правила пересадки
    def delete_transfer(self, transfer_id):

        with self.db.connect() as connection:

            connection.execute("""
                DELETE FROM transfers
                WHERE id = ?
            """, (transfer_id,))