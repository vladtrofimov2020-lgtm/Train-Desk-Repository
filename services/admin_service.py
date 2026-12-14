import sqlite3


class AdminService:

    def __init__(self, database):

        self.db = database

    # ===================================
    # Статистика базы данных
    # ===================================

    def get_statistics(self):

        tables = [
            "cities",
            "stations",
            "trains",
            "routes",
            "trips",
            "transfers"
        ]

        statistics = {}

        with self.db.connect() as connection:

            for table in tables:

                row = connection.execute(
                    f"SELECT COUNT(*) FROM {table}"
                ).fetchone()

                statistics[table] = row[0]

        return statistics

    # ===================================
    # Работа с городами
    # ===================================

    def get_cities(self):

        with self.db.connect() as connection:

            return connection.execute("""
                SELECT id, name
                FROM cities
                ORDER BY name
            """).fetchall()

    def add_city(self, name):

        name = name.strip()

        if not name:
            raise ValueError("Введите название города.")

        with self.db.connect() as connection:

            connection.execute("""
                INSERT INTO cities (name)
                VALUES (?)
            """, (name,))

    def update_city(self, city_id, name):

        name = name.strip()

        if not name:
            raise ValueError("Введите название города.")

        with self.db.connect() as connection:

            connection.execute("""
                UPDATE cities
                SET name = ?
                WHERE id = ?
            """, (name, city_id))

    def delete_city(self, city_id):

        with self.db.connect() as connection:

            count = connection.execute("""
                SELECT COUNT(*)
                FROM stations
                WHERE city_id = ?
            """, (city_id,)).fetchone()[0]

            if count > 0:

                raise ValueError(
                    "Нельзя удалить город, "
                    "в котором существуют станции."
                )

            connection.execute("""
                DELETE FROM cities
                WHERE id = ?
            """, (city_id,))

    # ===================================
    # Работа со станциями
    # ===================================

    def get_stations(self):

        with self.db.connect() as connection:

            return connection.execute("""
                SELECT
                    stations.id,
                    stations.name,
                    cities.name AS city,
                    cities.id AS city_id

                FROM stations

                JOIN cities
                    ON stations.city_id = cities.id

                ORDER BY stations.name
            """).fetchall()

    def add_station(self, name, city_id):

        name = name.strip()

        if not name:
            raise ValueError("Введите название станции.")

        with self.db.connect() as connection:

            connection.execute("""
                INSERT INTO stations
                (name, city_id)
                VALUES (?, ?)
            """, (name, city_id))

    def update_station(
        self,
        station_id,
        name,
        city_id
    ):

        name = name.strip()

        if not name:
            raise ValueError("Введите название станции.")

        with self.db.connect() as connection:

            connection.execute("""
                UPDATE stations

                SET name = ?,
                    city_id = ?

                WHERE id = ?
            """, (
                name,
                city_id,
                station_id
            ))

    def delete_station(self, station_id):

        with self.db.connect() as connection:

            checks = [
                (
                    "route_stops",
                    "station_id"
                ),
                (
                    "trip_stops",
                    "station_id"
                ),
                (
                    "transfers",
                    "from_station_id"
                ),
                (
                    "transfers",
                    "to_station_id"
                )
            ]

            for table, column in checks:

                count = connection.execute(
                    f"""
                    SELECT COUNT(*)
                    FROM {table}
                    WHERE {column} = ?
                    """,
                    (station_id,)
                ).fetchone()[0]

                if count > 0:

                    raise ValueError(
                        "Станция используется "
                        "в расписании, маршрутах "
                        "или пересадках."
                    )

            connection.execute("""
                DELETE FROM stations
                WHERE id = ?
            """, (station_id,))

    # ===================================
    # Работа с поездами
    # ===================================

    def get_trains(self):

        with self.db.connect() as connection:

            return connection.execute("""
                SELECT
                    id,
                    number,
                    train_type

                FROM trains

                ORDER BY number
            """).fetchall()

    def add_train(self, number, train_type):

        number = number.strip()
        train_type = train_type.strip()

        if not number or not train_type:

            raise ValueError(
                "Заполните все поля."
            )

        with self.db.connect() as connection:

            connection.execute("""
                INSERT INTO trains
                (number, train_type)
                VALUES (?, ?)
            """, (
                number,
                train_type
            ))

    def update_train(
        self,
        train_id,
        number,
        train_type
    ):

        number = number.strip()
        train_type = train_type.strip()

        if not number or not train_type:

            raise ValueError(
                "Заполните все поля."
            )

        with self.db.connect() as connection:

            connection.execute("""
                UPDATE trains

                SET number = ?,
                    train_type = ?

                WHERE id = ?
            """, (
                number,
                train_type,
                train_id
            ))

    def delete_train(self, train_id):

        with self.db.connect() as connection:

            count = connection.execute("""
                SELECT COUNT(*)

                FROM trips

                WHERE train_id = ?
            """, (train_id,)).fetchone()[0]

            if count > 0:

                raise ValueError(
                    "Нельзя удалить поезд, "
                    "для которого существуют рейсы."
                )

            connection.execute("""
                DELETE FROM trains
                WHERE id = ?
            """, (train_id,))