from dataclasses import dataclass
from datetime import datetime


@dataclass
class JourneyLeg:

    # Тип этапа: поезд, переезд или ожидание
    leg_type: str

    # Станция отправления
    from_station: str

    # Станция прибытия
    to_station: str

    # Время начала этапа
    departure_time: datetime

    # Время завершения этапа
    arrival_time: datetime

    # Номер и тип поезда
    train_number: str = ""
    train_type: str = ""

    @property
    def duration_minutes(self):

        duration = (
            self.arrival_time - self.departure_time
        )

        return int(duration.total_seconds() / 60)