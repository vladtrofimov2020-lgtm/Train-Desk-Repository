from dataclasses import dataclass
from datetime import datetime


@dataclass
class Departure:

    # Номер поезда
    train_number: str

    # Тип поезда
    train_type: str

    # Название маршрута
    route_name: str

    # Дата и время отправления
    departure_time: datetime

    # Дата и время прибытия
    arrival_time: datetime

    def has_departed(self, now: datetime) -> bool:

        return self.departure_time <= now

    def get_status(self, now: datetime) -> str:

        if self.has_departed(now):
            return "Отправился"

        return "Ожидается"

    def get_departure_string(self) -> str:

        return self.departure_time.strftime("%H:%M")

    def get_arrival_string(self) -> str:

        return self.arrival_time.strftime("%H:%M")