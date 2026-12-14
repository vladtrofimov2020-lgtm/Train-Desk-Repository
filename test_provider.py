from datetime import datetime, date, time

from database.database import Database
from providers.local_provider import LocalProvider
from config import Config


db = Database()
db.initialize()

provider = LocalProvider(db)

print("=" * 50)
print(Config.APP_NAME)
print("Проверка источника расписания")
print("=" * 50)

stations = provider.get_stations()

print(f"\nВсего станций: {len(stations)}")

departures = provider.get_departures(
    "Обнинское"
)

print(f"\nРейсов со станции: {len(departures)}")

for train in departures:

    print(
        f"Поезд №{train.train_number} | "
        f"{train.get_departure_string()} | "
        f"{train.route_name}"
    )

start_time = datetime.combine(
    date.today(),
    time(8, 0)
)

routes = provider.find_routes(
    "Обнинское",
    "Тверь",
    start_time,
    limit=Config.MAX_ROUTES
)

print(f"\nНайдено маршрутов: {len(routes)}")

for index, journey in enumerate(routes, start=1):

    print(
        f"Вариант {index}: "
        f"{journey.departure_time:%H:%M} — "
        f"{journey.arrival_time:%H:%M} | "
        f"Пересадок: {journey.transfer_count}"
    )

print("\nПроверка завершена.")