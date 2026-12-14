from PySide6.QtWidgets import (
    QFrame,
    QLabel,
    QVBoxLayout,
    QHBoxLayout,
    QSizePolicy
)


class JourneyCard(QFrame):

    def __init__(self, journey, parent=None):
        super().__init__(parent)

        self.journey = journey

        self.setObjectName("journeyContainer")

        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Minimum
        )

        self.main_layout = QVBoxLayout(self)

        self.main_layout.setContentsMargins(
            0, 0, 0, 0
        )

        self.main_layout.setSpacing(12)

        # Общая информация о маршруте
        self.create_summary()

        # Создание карточек этапов поездки
        for leg in self.journey.legs:

            if leg.leg_type == "train":

                self.create_train_card(leg)

            elif leg.leg_type == "transfer":

                self.create_transfer_card(leg)

            elif leg.leg_type == "waiting":

                self.create_waiting_card(leg)

    # Преобразование минут в часы и минуты
    @staticmethod
    def format_duration(minutes):

        hours = minutes // 60
        remaining = minutes % 60

        if hours == 0:
            return f"{remaining} мин."

        return f"{hours} ч {remaining} мин."

    # Создание текстовой надписи
    def create_label(self, text, object_name=None):

        label = QLabel(text)

        label.setWordWrap(True)

        if object_name:

            label.setObjectName(object_name)

        return label

    # Общая информация о маршруте
    def create_summary(self):

        card = QFrame()

        card.setObjectName("journeySummary")

        layout = QVBoxLayout(card)

        layout.setContentsMargins(
            20, 18, 20, 18
        )

        layout.setSpacing(10)

        title = self.create_label(
            "Оптимальный маршрут",
            "journeySummaryTitle"
        )

        layout.addWidget(title)

        # Время отправления и прибытия
        time_layout = QHBoxLayout()

        departure = self.create_label(
            self.journey.departure_time.strftime("%H:%M"),
            "journeySummaryTime"
        )

        arrow = self.create_label(
            "──────────→",
            "journeySummaryArrow"
        )

        arrival = self.create_label(
            self.journey.arrival_time.strftime("%H:%M"),
            "journeySummaryTime"
        )

        time_layout.addWidget(departure)
        time_layout.addStretch()
        time_layout.addWidget(arrow)
        time_layout.addStretch()
        time_layout.addWidget(arrival)

        layout.addLayout(time_layout)

        # Названия станций
        stations_layout = QHBoxLayout()

        stations_layout.addWidget(
            self.create_label(
                self.journey.legs[0].from_station,
                "journeySummaryText"
            ),
            1
        )

        stations_layout.addWidget(
            self.create_label(
                self.journey.legs[-1].to_station,
                "journeySummaryText"
            ),
            1
        )

        layout.addLayout(stations_layout)

        # Общая продолжительность
        duration = self.format_duration(
            self.journey.duration_minutes
        )

        information = self.create_label(
            f"В пути: {duration}  |  "
            f"Пересадок: {self.journey.transfer_count}",
            "journeySummaryText"
        )

        layout.addWidget(information)

        self.main_layout.addWidget(card)

    # Карточка поездки на поезде
    def create_train_card(self, leg):

        card = QFrame()

        card.setObjectName("trainCard")

        layout = QVBoxLayout(card)

        layout.setContentsMargins(
            20, 16, 20, 16
        )

        layout.setSpacing(10)

        title = self.create_label(
            f"🚆 Поезд №{leg.train_number}"
            f" · {leg.train_type}",
            "trainCardTitle"
        )

        layout.addWidget(title)

        # Отправление
        departure_layout = QHBoxLayout()

        departure_layout.addWidget(
            self.create_label(
                leg.departure_time.strftime("%H:%M"),
                "trainTime"
            )
        )

        departure_layout.addWidget(
            self.create_label(
                f"●  {leg.from_station}",
                "trainStation"
            ),
            1
        )

        layout.addLayout(departure_layout)

        # Время в пути
        duration = self.create_label(
            f"       │  "
            f"{self.format_duration(leg.duration_minutes)}",
            "trainDuration"
        )

        layout.addWidget(duration)

        # Прибытие
        arrival_layout = QHBoxLayout()

        arrival_layout.addWidget(
            self.create_label(
                leg.arrival_time.strftime("%H:%M"),
                "trainTime"
            )
        )

        arrival_layout.addWidget(
            self.create_label(
                f"●  {leg.to_station}",
                "trainStation"
            ),
            1
        )

        layout.addLayout(arrival_layout)

        self.main_layout.addWidget(card)

    # Карточка переезда между вокзалами
    def create_transfer_card(self, leg):

        card = QFrame()

        card.setObjectName("transferCard")

        layout = QVBoxLayout(card)

        layout.setContentsMargins(
            20, 15, 20, 15
        )

        layout.setSpacing(7)

        layout.addWidget(
            self.create_label(
                "🚇 Переезд между вокзалами",
                "transferTitle"
            )
        )

        layout.addWidget(
            self.create_label(
                f"{leg.from_station} → {leg.to_station}"
            )
        )

        layout.addWidget(
            self.create_label(
                f"{leg.departure_time:%H:%M} — "
                f"{leg.arrival_time:%H:%M}"
                f"  |  "
                f"{self.format_duration(leg.duration_minutes)}",
                "transferDetails"
            )
        )

        self.main_layout.addWidget(card)

    # Карточка ожидания поезда
    def create_waiting_card(self, leg):

        card = QFrame()

        card.setObjectName("waitingCard")

        layout = QVBoxLayout(card)

        layout.setContentsMargins(
            20, 15, 20, 15
        )

        layout.setSpacing(7)

        layout.addWidget(
            self.create_label(
                "🕒 Ожидание следующего поезда",
                "waitingTitle"
            )
        )

        layout.addWidget(
            self.create_label(
                leg.from_station
            )
        )

        layout.addWidget(
            self.create_label(
                f"{leg.departure_time:%H:%M} — "
                f"{leg.arrival_time:%H:%M}"
                f"  |  "
                f"{self.format_duration(leg.duration_minutes)}",
                "waitingDetails"
            )
        )

        self.main_layout.addWidget(card)