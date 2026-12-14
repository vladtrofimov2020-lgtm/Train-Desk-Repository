from datetime import date, timedelta


class TimetableGenerator:

    def __init__(self, database):

        self.db = database

    def generate(self, days=30):

        today = date.today()

        # Справочник дополнительных поездов
        trains = [
            (5, "6301", "Электричка"),
            (6, "6303", "Электричка"),
            (7, "6601", "Электричка"),
            (8, "7101", "Ласточка"),
            (9, "6402", "Электричка"),
            (10, "6401", "Электричка"),
            (11, "6308", "Электричка"),
            (12, "6604", "Электричка")
        ]

        # Дополнительные маршруты
        routes = [
            (3, "Москва — Обнинское"),
            (4, "Тверь — Москва"),
            (5, "Калуга — Москва"),
            (6, "Москва — Калуга")
        ]

        # Последовательность станций маршрутов
        route_stops = [
            (3, 2, 1),
            (3, 1, 2),

            (4, 4, 1),
            (4, 9, 2),
            (4, 8, 3),
            (4, 7, 4),
            (4, 3, 5),

            (5, 5, 1),
            (5, 6, 2),
            (5, 1, 3),
            (5, 2, 4),

            (6, 2, 1),
            (6, 1, 2),
            (6, 6, 3),
            (6, 5, 4)
        ]

        # Шаблоны ежедневного расписания
        timetable = [

            # Обнинское — Москва
            (1, 1, [
                (1, None, "08:20"),
                (2, "09:50", None)
            ]),

            (2, 1, [
                (1, None, "19:30"),
                (2, "21:00", None)
            ]),

            (11, 1, [
                (1, None, "12:00"),
                (2, "13:30", None)
            ]),

            # Москва — Тверь
            (3, 2, [
                (3, None, "10:50"),
                (7, "11:10", "11:12"),
                (8, "11:30", "11:32"),
                (9, "12:00", "12:02"),
                (4, "12:45", None)
            ]),

            (4, 2, [
                (3, None, "11:20"),
                (7, "11:32", "11:33"),
                (8, "11:45", "11:46"),
                (9, "12:00", "12:01"),
                (4, "12:30", None)
            ]),

            (12, 2, [
                (3, None, "22:00"),
                (7, "22:20", "22:22"),
                (8, "22:40", "22:42"),
                (9, "23:00", "23:02"),
                (4, "23:40", None)
            ]),

            # Москва — Обнинское
            (5, 3, [
                (2, None, "12:30"),
                (1, "14:00", None)
            ]),

            (6, 3, [
                (2, None, "18:30"),
                (1, "20:00", None)
            ]),

            # Тверь — Москва
            (7, 4, [
                (4, None, "07:00"),
                (9, "07:40", "07:42"),
                (8, "08:10", "08:12"),
                (7, "08:30", "08:32"),
                (3, "08:55", None)
            ]),

            (8, 4, [
                (4, None, "15:00"),
                (9, "15:30", "15:31"),
                (8, "15:45", "15:46"),
                (7, "15:58", "15:59"),
                (3, "16:10", None)
            ]),

            # Калуга — Москва
            (9, 5, [
                (5, None, "06:30"),
                (6, "07:10", "07:12"),
                (1, "07:40", "07:42"),
                (2, "09:15", None)
            ]),

            # Москва — Калуга
            (10, 6, [
                (2, None, "16:00"),
                (1, "17:30", "17:32"),
                (6, "18:00", "18:02"),
                (5, "18:45", None)
            ])
        ]

        with self.db.connect() as connection:

            # Добавляем поезда
            connection.executemany(
                """
                INSERT OR IGNORE INTO trains
                (id, number, train_type)
                VALUES (?, ?, ?)
                """,
                trains
            )

            # Добавляем маршруты
            connection.executemany(
                """
                INSERT OR IGNORE INTO routes
                (id, name)
                VALUES (?, ?)
                """,
                routes
            )

            # Добавляем остановки маршрутов
            connection.executemany(
                """
                INSERT OR IGNORE INTO route_stops
                (route_id, station_id, stop_order)
                VALUES (?, ?, ?)
                """,
                route_stops
            )

            # Создаём расписание на каждый день
            for day_offset in range(days + 1):

                trip_date = (
                    today + timedelta(days=day_offset)
                ).isoformat()

                for train_id, route_id, stops in timetable:

                    # Проверяем существование рейса
                    existing_trip = connection.execute(
                        """
                        SELECT id
                        FROM trips
                        WHERE train_id = ?
                        AND route_id = ?
                        AND trip_date = ?
                        """,
                        (train_id, route_id, trip_date)
                    ).fetchone()

                    if existing_trip is not None:

                        trip_id = existing_trip["id"]

                    else:

                        cursor = connection.execute(
                            """
                            INSERT INTO trips
                            (train_id, route_id, trip_date)
                            VALUES (?, ?, ?)
                            """,
                            (train_id, route_id, trip_date)
                        )

                        trip_id = cursor.lastrowid

                    # Добавляем расписание остановок
                    for stop_order, stop in enumerate(
                        stops,
                        start=1
                    ):

                        station_id, arrival, departure = stop

                        connection.execute(
                            """
                            INSERT OR IGNORE INTO trip_stops
                            (
                                trip_id,
                                station_id,
                                stop_order,
                                arrival_time,
                                departure_time
                            )
                            VALUES (?, ?, ?, ?, ?)
                            """,
                            (
                                trip_id,
                                station_id,
                                stop_order,
                                arrival,
                                departure
                            )
                        )

        print(
            f"Расписание создано "
            f"на {days} дней вперёд."
        )