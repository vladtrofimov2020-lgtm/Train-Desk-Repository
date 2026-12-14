from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QLabel,
    QPushButton,
    QComboBox,
    QDateEdit,
    QTimeEdit,
    QVBoxLayout,
    QHBoxLayout,
    QTabWidget,
    QMessageBox,
    QFrame,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
    QCompleter,
    QGridLayout,
    QScrollArea
)

from PySide6.QtCore import QDate, QTime, Qt
from database.database import Database
from datetime import datetime
from PySide6.QtCore import QTimer
from services.schedule_service import ScheduleService
from services.route_finder import RouteFinder


class MainWindow(QMainWindow):

    def __init__(self):

        super().__init__()

        # Настройки главного окна
        self.setWindowTitle("Train Desk")
        self.resize(1150, 800)
        self.setMinimumSize(800, 550)

         # Подключение к базе данных SQLite
        self.db = Database()

        self.schedule_service = ScheduleService(self.db)
        
        self.route_finder = RouteFinder(self.db)

        # Получение списка станций из базы данных
        self.stations = [
            station["name"]
            for station in self.db.get_stations()
        ]

        # Центральный виджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(25, 20, 25, 20)
        main_layout.setSpacing(15)

        # Заголовок программы
        title = QLabel("Train Desk")
        title.setObjectName("title")

        subtitle = QLabel(
            "Расписание и планирование железнодорожных поездок"
        )
        subtitle.setObjectName("subtitle")

        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)

        # Создание вкладок
        self.tabs = QTabWidget()

        self.tabs.addTab(
            self.create_route_page(),
            "Поиск маршрута"
        )

        self.tabs.addTab(
            self.create_schedule_page(),
            "Расписание"
        )

        self.tabs.addTab(
            self.create_admin_page(),
            "Администрирование"
        )

        main_layout.addWidget(self.tabs)

        self.statusBar().showMessage(
            "Train Desk v0.2 "
        )
         # Таймер автоматического обновления расписания
        self.schedule_timer = QTimer(self)
        self.schedule_timer.timeout.connect(
            self.load_schedule
        )
        # Обновление каждые 30 секунд
        self.schedule_timer.start(30000)


    # Создание поля выбора станции
    def create_station_box(self):

        combo = QComboBox()
        combo.setEditable(True)
        combo.setMinimumHeight(44)
        combo.addItems(self.stations)

        combo.setInsertPolicy(
            QComboBox.InsertPolicy.NoInsert
        )

        # Автодополнение названий станций
        completer = QCompleter(self.stations, combo)

        completer.setCaseSensitivity(
            Qt.CaseSensitivity.CaseInsensitive
        )

        completer.setFilterMode(
            Qt.MatchFlag.MatchContains
        )

        combo.setCompleter(completer)

        return combo

    # Страница поиска маршрутов
    def create_route_page(self):
        # Прокрутка защищает интерфейс от сжатия на небольших экранах.
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        page = QWidget()
        scroll.setWidget(page)
        layout = QVBoxLayout(page)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        heading = QLabel("Куда отправимся?")
        heading.setObjectName("heading")
        layout.addWidget(heading)

        search_card = QFrame()
        search_card.setObjectName("card")
        card_layout = QVBoxLayout(search_card)
        card_layout.setContentsMargins(20, 20, 20, 20)
        card_layout.setSpacing(16)

        # Сетка: подписи и поля находятся в разных строках.
        grid = QGridLayout()
        grid.setHorizontalSpacing(12)
        grid.setVerticalSpacing(8)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(2, 1)

        self.from_station = self.create_station_box()
        self.to_station = self.create_station_box()
        self.from_station.setCurrentText("Обнинское")
        self.to_station.setCurrentText("Тверь")

        swap_button = QPushButton("⇄")
        swap_button.setObjectName("swapButton")
        swap_button.setFixedWidth(54)
        swap_button.setMinimumHeight(44)
        swap_button.setToolTip("Поменять станции местами")
        swap_button.clicked.connect(self.swap_stations)

        grid.addWidget(QLabel("Откуда"), 0, 0)
        grid.addWidget(QLabel("Куда"), 0, 2)
        grid.addWidget(self.from_station, 1, 0)
        grid.addWidget(swap_button, 1, 1)
        grid.addWidget(self.to_station, 1, 2)

        self.date_edit = QDateEdit()
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDate(QDate.currentDate())
        self.date_edit.setMinimumDate(QDate.currentDate())
        self.date_edit.setDisplayFormat("dd.MM.yyyy")
        self.date_edit.setMinimumHeight(44)

        self.time_edit = QTimeEdit()
        self.time_edit.setTime(QTime.currentTime())
        self.time_edit.setDisplayFormat("HH:mm")
        self.time_edit.setMinimumHeight(44)

        grid.setRowMinimumHeight(2, 12)
        grid.addWidget(QLabel("Дата поездки"), 3, 0)
        grid.addWidget(QLabel("Отправление после"), 3, 2)
        grid.addWidget(self.date_edit, 4, 0)
        grid.addWidget(self.time_edit, 4, 2)

        grid.setRowMinimumHeight(5, 12)
        grid.addWidget(QLabel("Критерий поиска"), 6, 0, 1, 3)

        self.search_type = QComboBox()
        self.search_type.addItems([
            "Самое раннее прибытие",
            "Минимум пересадок"
        ])
        self.search_type.setMinimumHeight(44)
        grid.addWidget(self.search_type, 7, 0, 1, 3)
        card_layout.addLayout(grid)

        search_button = QPushButton("Найти маршрут")
        search_button.setMinimumHeight(44)
        search_button.clicked.connect(self.search_route)
        card_layout.addWidget(search_button)

        layout.addWidget(search_card)

        result_title = QLabel("Результаты поиска")
        result_title.setObjectName("heading")
        layout.addWidget(result_title)

        self.result_label = QLabel(
            "Выберите станции, дату и время поездки."
        )
        self.result_label.setObjectName("result")
        self.result_label.setWordWrap(True)
        self.result_label.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        self.result_label.setMinimumHeight(100)
        layout.addWidget(self.result_label)
        layout.addStretch()

        return scroll

    # Страница расписания
    def create_schedule_page(self):

        page = QWidget()

        layout = QVBoxLayout(page)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        heading = QLabel("Расписание поездов")
        heading.setObjectName("heading")

        layout.addWidget(heading)

        layout.addWidget(QLabel("Выберите станцию"))

        self.schedule_station = self.create_station_box()

        layout.addWidget(self.schedule_station)

        # Таблица ближайших поездов
        layout.addWidget(QLabel("Ближайшие отправления"))

        self.upcoming_table = self.create_train_table()

        layout.addWidget(self.upcoming_table)

        # Кнопка отображения ушедших поездов
        self.past_button = QPushButton(
            "Показать отправившиеся поезда"
        )

        self.past_button.setCheckable(True)

        self.past_button.toggled.connect(
            self.toggle_past_trains
        )

        layout.addWidget(self.past_button)

        # Таблица отправившихся поездов
        self.past_table = self.create_train_table()
        self.past_table.hide()

        layout.addWidget(self.past_table)

        # Обновление при изменении выбранной станции
        self.schedule_station.currentTextChanged.connect(
            self.load_schedule
        )

        # Первоначальная загрузка расписания
        self.load_schedule()

        return page

    # Создание таблицы поездов
    def create_train_table(self):

        table = QTableWidget()

        table.setColumnCount(5)

        table.setHorizontalHeaderLabels([
            "Номер",
            "Маршрут",
            "Отправление",
            "Прибытие",
            "Статус"
        ])

        table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        table.verticalHeader().setVisible(False)
        table.setAlternatingRowColors(True)

        return table

    # Загрузка расписания из SQLite
    def load_schedule(self):

        station = self.schedule_station.currentText().strip()

        departures = self.schedule_service.get_departures(
            station
        )

        upcoming, past = (
            self.schedule_service.split_departures(departures)
        )

        now = datetime.now()

        upcoming_data = []
        past_data = []

        for train in upcoming:

            upcoming_data.append([
                train.train_number,
                train.route_name,
                train.get_departure_string(),
                train.get_arrival_string(),
                train.get_status(now)
            ])

        for train in past:

            past_data.append([
                train.train_number,
                train.route_name,
                train.get_departure_string(),
                train.get_arrival_string(),
                train.get_status(now)
            ])

        self.fill_table(
            self.upcoming_table,
            upcoming_data
        )

        self.fill_table(
            self.past_table,
            past_data
        )

        self.past_count = len(past)

        self.toggle_past_trains(
            self.past_button.isChecked()
        )

        self.statusBar().showMessage(
            f"Станция: {station} | "
            f"Ближайших поездов: {len(upcoming)} | "
            f"Отправившихся: {len(past)}"
        )

    # Заполнение таблицы
    def fill_table(self, table, data):

        table.setRowCount(len(data))

        for row, train in enumerate(data):

            for column, value in enumerate(train):

                item = QTableWidgetItem(str(value))
                table.setItem(row, column, item)

    # Страница администратора
    def create_admin_page(self):

        page = QWidget()
        layout = QVBoxLayout(page)

        heading = QLabel("Управление расписанием")
        heading.setObjectName("heading")

        layout.addWidget(heading)

        layout.addWidget(
            QLabel(
                "Административный модуль будет подключён "
                "после создания базы данных."
            )
        )

        layout.addStretch()

        return page

    # Обмен станций местами
    def swap_stations(self):

        departure = self.from_station.currentText()
        destination = self.to_station.currentText()

        self.from_station.setCurrentText(destination)
        self.to_station.setCurrentText(departure)

        # Поиск оптимального маршрута
    def search_route(self):

        departure = self.from_station.currentText().strip()
        destination = self.to_station.currentText().strip()

        # Получаем существующие станции
        station_names = {
            name.casefold(): name
            for name in self.stations
        }

        # Проверяем корректность станций
        if (
            departure.casefold() not in station_names
            or destination.casefold() not in station_names
        ):

            QMessageBox.warning(
                self,
                "Ошибка",
                "Выберите существующие станции из списка."
            )

            return

        # Получаем правильное написание названий
        departure = station_names[departure.casefold()]
        destination = station_names[destination.casefold()]

        # Проверяем совпадение станций
        if departure == destination:

            QMessageBox.warning(
                self,
                "Ошибка",
                "Станции отправления и прибытия "
                "не должны совпадать."
            )

            return

        # Получаем выбранную дату
        selected_date = self.date_edit.date()

        # Получаем выбранное время
        selected_time = self.time_edit.time()

        # Объединяем дату и время
        start_time = datetime(
            selected_date.year(),
            selected_date.month(),
            selected_date.day(),
            selected_time.hour(),
            selected_time.minute()
        )

        # Определяем критерий поиска
        if self.search_type.currentIndex() == 0:

            criterion = "earliest"

        else:

            criterion = "transfers"

        # Выполняем поиск маршрута
        journey = self.route_finder.find_route(
            departure,
            destination,
            start_time,
            criterion
        )

        # Если подходящий маршрут отсутствует
        if journey is None:

            self.result_label.setText(
                "Подходящий маршрут не найден.\n\n"
                "Попробуйте изменить время отправления "
                "или выбрать другие станции."
            )

            self.statusBar().showMessage(
                "Маршрут не найден"
            )

            return

        # Формируем результаты поиска
        self.show_journey(journey)

        self.statusBar().showMessage(
            "Оптимальный маршрут найден"
        )
            # Преобразование минут в часы и минуты
    def format_duration(self, minutes):

        hours = minutes // 60
        remaining_minutes = minutes % 60

        if hours == 0:

            return f"{remaining_minutes} мин."

        return f"{hours} ч. {remaining_minutes} мин."

    # Отображение найденного маршрута
    def show_journey(self, journey):

        lines = []

        lines.append("ОПТИМАЛЬНЫЙ МАРШРУТ")
        lines.append("=" * 45)

        lines.append(
            f"Отправление: "
            f"{journey.departure_time:%H:%M}"
        )

        lines.append(
            f"Прибытие: "
            f"{journey.arrival_time:%H:%M}"
        )

        lines.append(
            f"Общее время поездки: "
            f"{self.format_duration(journey.duration_minutes)}"
        )

        lines.append(
            f"Количество пересадок: "
            f"{journey.transfer_count}"
        )

        lines.append("=" * 45)

        # Перебираем этапы маршрута
        for leg in journey.legs:

            lines.append("")

            # Поездка на поезде
            if leg.leg_type == "train":

                lines.append(
                    f"🚆 Поезд №{leg.train_number}"
                    f" — {leg.train_type}"
                )

                lines.append(
                    f"{leg.from_station}"
                )

                lines.append(
                    f"Отправление: "
                    f"{leg.departure_time:%H:%M}"
                )

                lines.append(
                    f"↓"
                )

                lines.append(
                    f"{leg.to_station}"
                )

                lines.append(
                    f"Прибытие: "
                    f"{leg.arrival_time:%H:%M}"
                )

                lines.append(
                    f"В пути: "
                    f"{self.format_duration(leg.duration_minutes)}"
                )

            # Переезд между вокзалами
            elif leg.leg_type == "transfer":

                lines.append(
                    "🚇 Переезд между вокзалами"
                )

                lines.append(
                    f"{leg.from_station} → "
                    f"{leg.to_station}"
                )

                lines.append(
                    f"Время переезда: "
                    f"{self.format_duration(leg.duration_minutes)}"
                )

            # Ожидание следующего поезда
            elif leg.leg_type == "waiting":

                lines.append(
                    "🕒 Ожидание следующего поезда"
                )

                lines.append(
                    f"Станция: {leg.from_station}"
                )

                lines.append(
                    f"Время ожидания: "
                    f"{self.format_duration(leg.duration_minutes)}"
                )

            lines.append("-" * 45)

        self.result_label.setText(
            "\n".join(lines)
        )
            # Показ и скрытие отправившихся поездов
    def toggle_past_trains(self, checked):

        self.past_table.setVisible(checked)

        count = getattr(self, "past_count", 0)

        if checked:

            self.past_button.setText(
                f"Скрыть отправившиеся поезда ({count})"
            )

        else:

            self.past_button.setText(
                f"Показать отправившиеся поезда ({count})"
            )

    