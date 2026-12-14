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
from ui.journey_card import JourneyCard
from services.alternative_routes import AlternativeRoutes
from ui.admin_page import AdminPage
from services.user_service import UserService
from ui.saved_routes_page import SavedRoutesPage

from PySide6.QtCore import QDate, QTime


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

        self.alternative_finder = AlternativeRoutes(self.db)

        self.user_service = UserService(self.db)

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

        self.favorites_page = SavedRoutesPage(
            self.user_service,
            mode="favorites"
        )

        self.history_page = SavedRoutesPage(
            self.user_service,
            mode="history"
        )

        self.favorites_page.route_requested.connect(
            self.restore_saved_route
        )

        self.history_page.route_requested.connect(
            self.restore_saved_route
        )

        self.tabs.addTab(
            self.favorites_page,
            "★ Избранное"
        )

        self.tabs.addTab(
            self.history_page,
            "История"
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
            "Минимум пересадок",
            "Минимальное время в пути",
            "Комфортная пересадка"
        ])
        self.search_type.setMinimumHeight(44)
        grid.addWidget(self.search_type, 7, 0, 1, 3)
        card_layout.addLayout(grid)

        search_button = QPushButton("Найти маршрут")
        search_button.setMinimumHeight(44)
        search_button.clicked.connect(self.search_route)
        card_layout.addWidget(search_button)

        self.favorite_button = QPushButton(
            "☆ Добавить направление в избранное"
        )

        self.favorite_button.setObjectName(
            "favoriteButton"
        )

        self.favorite_button.clicked.connect(
            self.add_current_favorite
        )

        layout.addWidget(
            self.favorite_button
        )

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
                # Контейнер для карточек маршрута
        self.journey_container = QWidget()

        self.journey_layout = QVBoxLayout(
            self.journey_container
        )

        self.journey_layout.setContentsMargins(
            0, 0, 0, 0
        )

        self.journey_layout.setSpacing(12)

        layout.addWidget(self.journey_container)

        self.journey_container.hide()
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

        self.admin_page = AdminPage(self.db)

        self.admin_page.data_changed.connect(
            self.refresh_station_lists
        )

        return self.admin_page

    # Обмен станций местами
    def swap_stations(self):

        departure = self.from_station.currentText()
        destination = self.to_station.currentText()

        self.from_station.setCurrentText(destination)
        self.to_station.setCurrentText(departure)

     # Поиск альтернативных маршрутов
    def search_route(self):

        self.clear_journey()

        departure = self.from_station.currentText().strip()
        destination = self.to_station.currentText().strip()

        station_names = {
            name.casefold(): name
            for name in self.stations
        }

        if (
            departure.casefold() not in station_names
            or destination.casefold() not in station_names
        ):

            self.result_label.setText(
                "Выберите существующие станции из списка."
            )

            return

        departure = station_names[departure.casefold()]
        destination = station_names[destination.casefold()]

        if departure == destination:

            self.result_label.setText(
                "Станции отправления и прибытия "
                "не должны совпадать."
            )

            return

        selected_date = self.date_edit.date()
        selected_time = self.time_edit.time()

        start_time = datetime(
            selected_date.year(),
            selected_date.month(),
            selected_date.day(),
            selected_time.hour(),
            selected_time.minute()
        )

        criteria = [
            "earliest",
            "transfers",
            "duration",
            "comfort"
        ]

        criterion = criteria[
            self.search_type.currentIndex()
        ]

        journeys = self.alternative_finder.find_routes(
            departure,
            destination,
            start_time,
            limit=5,
            criterion=criterion
        )
                # Сохраняем запрос в историю
        self.user_service.save_search(
            departure,
            destination,
            start_time,
            criterion,
            len(journeys)
        )

        self.history_page.refresh()

        if not journeys:

            self.result_label.setText(
                "Подходящие маршруты не найдены.\n\n"
                "Попробуйте изменить время отправления "
                "или выбрать другие станции."
            )

            self.statusBar().showMessage(
                "Маршруты не найдены"
            )

            return

        self.show_alternative_routes(journeys)

        self.statusBar().showMessage(
            f"Найдено маршрутов: {len(journeys)}"
        )

            # Преобразование минут в часы и минуты
    def format_duration(self, minutes):

        hours = minutes // 60
        remaining_minutes = minutes % 60

        if hours == 0:

            return f"{remaining_minutes} мин."

        return f"{hours} ч. {remaining_minutes} мин."
    
        # Очистка предыдущего маршрута
    def clear_journey(self):

        while self.journey_layout.count():

            item = self.journey_layout.takeAt(0)

            widget = item.widget()

            if widget is not None:

                widget.deleteLater()

        self.journey_container.hide()
        self.result_label.show()

            # Отображение альтернативных маршрутов
    def show_alternative_routes(self, journeys):

        self.clear_journey()

        self.result_label.hide()

        route_tabs = QTabWidget()

        route_tabs.setObjectName("alternativeTabs")

        for index, journey in enumerate(
            journeys,
            start=1
        ):

            card = JourneyCard(journey)

            tab_name = (
                f"Вариант {index} | "
                f"{journey.arrival_time:%H:%M}"
            )

            if index == 1:

                tab_name = (
                    f"Лучший | "
                    f"{journey.arrival_time:%H:%M}"
                )

            route_tabs.addTab(
                card,
                tab_name
            )

        self.journey_layout.addWidget(route_tabs)

        self.journey_container.show()

        
        # Графическое отображение маршрута
    def show_journey(self, journey):

        self.clear_journey()

        self.result_label.hide()

        card = JourneyCard(journey)

        self.journey_layout.addWidget(card)

        self.journey_container.show()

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

    def refresh_station_lists(self):

        self.stations = [
            station["name"]
            for station in self.db.get_stations()
        ]

        station_boxes = [
            self.from_station,
            self.to_station,
            self.schedule_station
        ]

        for box in station_boxes:

            previous_text = box.currentText()

            box.blockSignals(True)

            box.clear()

            box.addItems(self.stations)

            index = box.findText(previous_text)

            if index >= 0:

                box.setCurrentIndex(index)

            if box.completer() is not None:

                box.completer().setModel(
                    box.model()
                )

            box.blockSignals(False)

        self.clear_journey()

        self.result_label.setText(
            "Данные обновлены. "
            "Выполните новый поиск маршрута."
        )

        self.load_schedule()

        self.statusBar().showMessage(
            "Справочники успешно обновлены"
        )
    # Добавление направления в избранное
    def add_current_favorite(self):

        departure = self.from_station.currentText().strip()

        destination = self.to_station.currentText().strip()

        try:

            added = self.user_service.add_favorite(
                departure,
                destination
            )

            self.favorites_page.refresh()

            if added:

                QMessageBox.information(
                    self,
                    "Избранное",
                    "Направление добавлено в избранное."
                )

            else:

                QMessageBox.information(
                    self,
                    "Избранное",
                    "Это направление уже сохранено."
                )

        except ValueError as error:

            QMessageBox.warning(
                self,
                "Ошибка",
                str(error)
            )

    # Восстановление сохранённого маршрута
    def restore_saved_route(
        self,
        departure,
        destination,
        saved_date,
        saved_time,
        criterion
    ):

        self.from_station.setCurrentText(
            departure
        )

        self.to_station.setCurrentText(
            destination
        )

        if saved_date:

            selected_date = QDate.fromString(
                saved_date,
                "yyyy-MM-dd"
            )

            if (
                selected_date.isValid()
                and selected_date >= QDate.currentDate()
            ):

                self.date_edit.setDate(
                    selected_date
                )

            else:

                self.date_edit.setDate(
                    QDate.currentDate()
                )

        else:

            self.date_edit.setDate(
                QDate.currentDate()
            )

        if saved_time:

            selected_time = QTime.fromString(
                saved_time,
                "HH:mm"
            )

            if selected_time.isValid():

                self.time_edit.setTime(
                    selected_time
                )

        else:

            self.time_edit.setTime(
                QTime.currentTime()
            )

        criteria = {
            "earliest": 0,
            "transfers": 1,
            "duration": 2,
            "comfort": 3
        }

        self.search_type.setCurrentIndex(
            criteria.get(criterion, 0)
        )

        self.tabs.setCurrentIndex(0)

        self.search_route()
    