import sqlite3

from pathlib import Path
from contextlib import contextmanager


class Database:

    def __init__(self):

        # Определяем путь к папке database
        self.base_dir = Path(__file__).resolve().parent

        # Путь к файлу базы данных
        self.db_path = self.base_dir / "train_desk.db"

    @contextmanager
    def connect(self):

        # Подключение к SQLite
        connection = sqlite3.connect(self.db_path)

        try:
            # Получение записей по названиям столбцов
            connection.row_factory = sqlite3.Row

            # Включаем поддержку внешних ключей
            connection.execute("PRAGMA foreign_keys = ON")

            yield connection

            # Сохранение изменений
            connection.commit()

        except Exception:

            # Отмена изменений при ошибке
            connection.rollback()
            raise

        finally:

            # Закрытие соединения
            connection.close()

    def initialize(self):

        # Получаем пути к SQL-файлам
        schema_path = self.base_dir / "schema.sql"
        seed_path = self.base_dir / "seed.sql"

        with self.connect() as connection:

            # Создаём таблицы
            connection.executescript(
                schema_path.read_text(encoding="utf-8")
            )

            # Добавляем первоначальные данные
            connection.executescript(
                seed_path.read_text(encoding="utf-8")
            )

        print("База данных успешно инициализирована.")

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