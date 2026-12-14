from datetime import datetime, date, time

from database.database import Database
from services.alternative_routes import AlternativeRoutes


db = Database()
db.initialize()

finder = AlternativeRoutes(db)

start_time = datetime.combine(
    date.today(),
    time(8, 0)
)

routes = finder.find_routes(
    "Обнинское",
    "Тверь",
    start_time,
    limit=5
)

print(f"\nНайдено маршрутов: {len(routes)}")

for index, journey in enumerate(routes, start=1):

    print("\n" + "=" * 50)

    print(f"МАРШРУТ №{index}")

    print(
        f"Отправление: "
        f"{journey.departure_time:%H:%M}"
    )

    print(
        f"Прибытие: "
        f"{journey.arrival_time:%H:%M}"
    )

    print(
        f"Время поездки: "
        f"{journey.duration_minutes} мин."
    )

    print(
        f"Пересадок: "
        f"{journey.transfer_count}"
    )

    for leg in journey.legs:

        if leg.leg_type == "train":

            print(
                f"Поезд №{leg.train_number}: "
                f"{leg.from_station} → "
                f"{leg.to_station}"
            )