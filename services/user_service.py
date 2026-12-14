class UserService:

    def __init__(self, database):

        self.db = database

    # Получение идентификатора станции
    def get_station_id(self, station_name):

        for station in self.db.get_stations():

            if (
                station["name"].casefold()
                == station_name.strip().casefold()
            ):

                return station["id"]

        raise ValueError("Станция не найдена.")

    # ===================================
    # Избранные маршруты
    # ===================================

    def add_favorite(
        self,
        departure_station,
        arrival_station
    ):

        from_id = self.get_station_id(
            departure_station
        )

        to_id = self.get_station_id(
            arrival_station
        )

        if from_id == to_id:

            raise ValueError(
                "Станции не должны совпадать."
            )

        with self.db.connect() as connection:

            cursor = connection.execute("""
                INSERT OR IGNORE INTO favorites
                (
                    from_station_id,
                    to_station_id
                )
                VALUES (?, ?)
            """, (
                from_id,
                to_id
            ))

            return cursor.rowcount > 0

    def get_favorites(self):

        with self.db.connect() as connection:

            return connection.execute("""
                SELECT
                    favorites.id,

                    start_station.name AS from_name,

                    end_station.name AS to_name,

                    favorites.created_at

                FROM favorites

                JOIN stations AS start_station
                    ON favorites.from_station_id =
                       start_station.id

                JOIN stations AS end_station
                    ON favorites.to_station_id =
                       end_station.id

                ORDER BY favorites.id DESC
            """).fetchall()

    def delete_favorite(self, favorite_id):

        with self.db.connect() as connection:

            connection.execute("""
                DELETE FROM favorites
                WHERE id = ?
            """, (favorite_id,))

    # ===================================
    # История поиска
    # ===================================

    def save_search(
        self,
        departure_station,
        arrival_station,
        start_time,
        criterion,
        result_count
    ):

        from_id = self.get_station_id(
            departure_station
        )

        to_id = self.get_station_id(
            arrival_station
        )

        with self.db.connect() as connection:

            connection.execute("""
                INSERT INTO search_history
                (
                    from_station_id,
                    to_station_id,
                    search_date,
                    search_time,
                    criterion,
                    result_count
                )

                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                from_id,
                to_id,
                start_time.strftime("%Y-%m-%d"),
                start_time.strftime("%H:%M"),
                criterion,
                result_count
            ))

            # Храним последние 100 запросов
            connection.execute("""
                DELETE FROM search_history

                WHERE id NOT IN
                (
                    SELECT id

                    FROM search_history

                    ORDER BY id DESC

                    LIMIT 100
                )
            """)

    def get_history(self):

        with self.db.connect() as connection:

            return connection.execute("""
                SELECT
                    search_history.id,

                    start_station.name AS from_name,

                    end_station.name AS to_name,

                    search_history.search_date,

                    search_history.search_time,

                    search_history.criterion,

                    search_history.result_count,

                    search_history.created_at

                FROM search_history

                JOIN stations AS start_station
                    ON search_history.from_station_id =
                       start_station.id

                JOIN stations AS end_station
                    ON search_history.to_station_id =
                       end_station.id

                ORDER BY search_history.id DESC
            """).fetchall()

    def delete_history_record(self, record_id):

        with self.db.connect() as connection:

            connection.execute("""
                DELETE FROM search_history

                WHERE id = ?
            """, (record_id,))

    def clear_history(self):

        with self.db.connect() as connection:

            connection.execute("""
                DELETE FROM search_history
            """)