import sqlite3

from pathlib import Path
from contextlib import contextmanager


class Database:

    def __init__(self):

        self.base_dir = Path(__file__).resolve().parent

        self.db_path = self.base_dir / "train_desk.db"

    @contextmanager
    def connect(self):

        connection = sqlite3.connect(self.db_path)

        try:

            connection.row_factory = sqlite3.Row

            connection.execute(
                "PRAGMA foreign_keys = ON"
            )

            yield connection

            connection.commit()

        except Exception:

            connection.rollback()
            raise

        finally:

            connection.close()

    def initialize(self):

        schema_path = self.base_dir / "schema.sql"

        seed_path = self.base_dir / "seed.sql"

        with self.connect() as connection:

            connection.executescript(
                schema_path.read_text(
                    encoding="utf-8"
                )
            )

            connection.executescript(
                seed_path.read_text(
                    encoding="utf-8"
                )
            )

        # Подключение генератора расписания
        from database.timetable_generator import (
            TimetableGenerator
        )

        generator = TimetableGenerator(self)

        generator.generate(days=30)

        print(
            "База данных успешно инициализирована."
        )

    def get_stations(self):

        with self.connect() as connection:

            cursor = connection.execute("""
                SELECT
                    stations.id,
                    stations.name,
                    cities.name AS city

                FROM stations

                JOIN cities
                    ON stations.city_id = cities.id

                ORDER BY stations.name
            """)

            return cursor.fetchall()