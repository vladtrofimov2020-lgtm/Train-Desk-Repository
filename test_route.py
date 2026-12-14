from datetime import datetime, date, time

from database.database import Database
from services.route_finder import RouteFinder


db = Database()

db.initialize()

finder = RouteFinder(db)

start_time = datetime.combine(
    date.today(),
    time(8, 0)
)

journey = finder.find_route(
    "Обнинское",
    "Тверь",
    start_time
)

if journey is None:

    print("Маршрут не найден.")

else:

    print("=" * 60)
    print("ОПТИМАЛЬНЫЙ МАРШРУТ")
    print("=" * 60)

    for leg in journey.legs:

        if leg.leg_type == "train":

            print(
                f"\nПоезд №{leg.train_number}"
            )

        elif leg.leg_type == "transfer":

            print("\nПереезд между вокзалами")

        elif leg.leg_type == "waiting":

            print("\nОжидание поезда")

        print(
            f"{leg.from_station} → "
            f"{leg.to_station}"
        )

        print(
            f"{leg.departure_time:%H:%M} — "
            f"{leg.arrival_time:%H:%M}"
        )

        print(
            f"Продолжительность: "
            f"{leg.duration_minutes} мин."
        )

    print("\n" + "=" * 60)

    print(
        f"Общее время: "
        f"{journey.duration_minutes} мин."
    )

    print(
        f"Количество пересадок: "
        f"{journey.transfer_count}"
    )