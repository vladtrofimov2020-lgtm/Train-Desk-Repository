import sqlite3

from PySide6.QtCore import Signal, QDate

from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QVBoxLayout,
    QHBoxLayout,
    QFormLayout,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QComboBox,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QDialog,
    QDialogButtonBox,
    QMessageBox,
    QDateEdit,
    QSpinBox,
    QHeaderView,
    QAbstractItemView
)

from services.timetable_admin_service import (
    TimetableAdminService
)


class TimetableAdminPage(QWidget):

    data_changed = Signal()

    def __init__(self, database, parent=None):

        super().__init__(parent)

        self.service = TimetableAdminService(database)

        layout = QVBoxLayout(self)

        self.tabs = QTabWidget()

        self.tabs.addTab(
            self.create_routes_page(),
            "Маршруты"
        )

        self.tabs.addTab(
            self.create_trips_page(),
            "Рейсы"
        )

        self.tabs.addTab(
            self.create_transfers_page(),
            "Пересадки"
        )

        layout.addWidget(self.tabs)

        self.refresh_all()

    # Создание таблицы
    def create_table(self, headers):

        table = QTableWidget()

        table.setColumnCount(len(headers))

        table.setHorizontalHeaderLabels(headers)

        table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )

        table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        table.setAlternatingRowColors(True)

        table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        table.verticalHeader().hide()

        return table

    # Заполнение таблицы
    def fill_table(self, table, rows):

        table.clearContents()

        table.setRowCount(len(rows))

        for row_index, row in enumerate(rows):

            for column_index, value in enumerate(row):

                table.setItem(
                    row_index,
                    column_index,
                    QTableWidgetItem(
                        "" if value is None else str(value)
                    )
                )

    # Получение выбранного ID
    def selected_id(self, table):

        row = table.currentRow()

        if row < 0:

            QMessageBox.warning(
                self,
                "Внимание",
                "Выберите запись в таблице."
            )

            return None

        return int(table.item(row, 0).text())

    # Страница маршрутов
    def create_routes_page(self):

        page = QWidget()

        layout = QVBoxLayout(page)

        self.routes_table = self.create_table([
            "ID",
            "Название маршрута",
            "Количество станций"
        ])

        layout.addWidget(self.routes_table)

        buttons = QHBoxLayout()

        add_button = QPushButton("+ Создать маршрут")
        view_button = QPushButton("Остановки")
        delete_button = QPushButton("Удалить")

        add_button.clicked.connect(self.add_route)
        view_button.clicked.connect(self.view_route)
        delete_button.clicked.connect(self.delete_route)

        buttons.addWidget(add_button)
        buttons.addWidget(view_button)
        buttons.addWidget(delete_button)

        layout.addLayout(buttons)

        return page

    # Страница рейсов
    def create_trips_page(self):

        page = QWidget()

        layout = QVBoxLayout(page)

        self.trip_date = QDateEdit()

        self.trip_date.setCalendarPopup(True)

        self.trip_date.setDate(QDate.currentDate())

        self.trip_date.setDisplayFormat("dd.MM.yyyy")

        self.trip_date.dateChanged.connect(
            self.refresh_trips
        )

        layout.addWidget(QLabel("Дата расписания:"))

        layout.addWidget(self.trip_date)

        self.trips_table = self.create_table([
            "ID",
            "Поезд",
            "Маршрут",
            "Дата"
        ])

        layout.addWidget(self.trips_table)

        buttons = QHBoxLayout()

        add_button = QPushButton("+ Добавить рейс")
        view_button = QPushButton("Расписание рейса")
        delete_button = QPushButton("Удалить")

        add_button.clicked.connect(self.add_trip)
        view_button.clicked.connect(self.view_trip)
        delete_button.clicked.connect(self.delete_trip)

        buttons.addWidget(add_button)
        buttons.addWidget(view_button)
        buttons.addWidget(delete_button)

        layout.addLayout(buttons)

        return page

    # Страница пересадок
    def create_transfers_page(self):

        page = QWidget()

        layout = QVBoxLayout(page)

        self.transfers_table = self.create_table([
            "ID",
            "Откуда",
            "Куда",
            "Переезд, мин.",
            "Запас, мин."
        ])

        layout.addWidget(self.transfers_table)

        buttons = QHBoxLayout()

        add_button = QPushButton(
            "Добавить / изменить"
        )

        delete_button = QPushButton("Удалить")

        add_button.clicked.connect(
            self.add_transfer
        )

        delete_button.clicked.connect(
            self.delete_transfer
        )

        buttons.addWidget(add_button)
        buttons.addWidget(delete_button)

        layout.addLayout(buttons)

        return page

    # Обновление всех таблиц
    def refresh_all(self):

        self.fill_table(
            self.routes_table,
            self.service.get_routes()
        )

        self.refresh_trips()

        self.fill_table(
            self.transfers_table,
            self.service.get_transfers()
        )

    def refresh_trips(self, *args):

        selected_date = self.trip_date.date().toPython()

        self.fill_table(
            self.trips_table,
            self.service.get_trips(selected_date)
        )

    # Создание стандартных кнопок диалога
    def create_dialog_buttons(
        self,
        dialog,
        layout,
        save_function
    ):

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok
            |
            QDialogButtonBox.StandardButton.Cancel
        )

        buttons.button(
            QDialogButtonBox.StandardButton.Ok
        ).setText("Сохранить")

        buttons.button(
            QDialogButtonBox.StandardButton.Cancel
        ).setText("Отмена")

        buttons.accepted.connect(save_function)

        buttons.rejected.connect(dialog.reject)

        layout.addWidget(buttons)

    # Уведомление об изменении данных
    def notify_changed(self):

        self.refresh_all()

        self.data_changed.emit()

    # Добавление маршрута
    def add_route(self):

        dialog = QDialog(self)

        dialog.setWindowTitle("Создание маршрута")

        dialog.resize(600, 500)

        layout = QVBoxLayout(dialog)

        name_edit = QLineEdit()

        name_edit.setPlaceholderText(
            "Название маршрута"
        )

        layout.addWidget(name_edit)

        station_box = QComboBox()

        for station in self.service.get_stations():

            station_box.addItem(
                station["name"],
                station["id"]
            )

        layout.addWidget(station_box)

        station_list = QListWidget()

        layout.addWidget(station_list)

        add_button = QPushButton(
            "+ Добавить станцию в маршрут"
        )

        remove_button = QPushButton(
            "Убрать выбранную станцию"
        )

        up_button = QPushButton("Выше")
        down_button = QPushButton("Ниже")

        layout.addWidget(add_button)
        layout.addWidget(remove_button)

        order_buttons = QHBoxLayout()

        order_buttons.addWidget(up_button)
        order_buttons.addWidget(down_button)

        layout.addLayout(order_buttons)

        def add_station():

            station_id = station_box.currentData()

            if station_id is None:
                return

            existing_ids = [
                station_list.item(i).data(256)
                for i in range(station_list.count())
            ]

            if station_id in existing_ids:

                QMessageBox.warning(
                    dialog,
                    "Ошибка",
                    "Станция уже добавлена."
                )

                return

            item = QListWidgetItem(
                station_box.currentText()
            )

            item.setData(256, station_id)

            station_list.addItem(item)

        def remove_station():

            row = station_list.currentRow()

            if row >= 0:

                station_list.takeItem(row)

        def move_station(offset):

            row = station_list.currentRow()

            target = row + offset

            if row < 0:
                return

            if not 0 <= target < station_list.count():
                return

            item = station_list.takeItem(row)

            station_list.insertItem(target, item)

            station_list.setCurrentRow(target)

        add_button.clicked.connect(add_station)
        remove_button.clicked.connect(remove_station)

        up_button.clicked.connect(
            lambda: move_station(-1)
        )

        down_button.clicked.connect(
            lambda: move_station(1)
        )

        def save():

            try:

                station_ids = [
                    station_list.item(i).data(256)
                    for i in range(station_list.count())
                ]

                self.service.add_route(
                    name_edit.text(),
                    station_ids
                )

                dialog.accept()

            except (ValueError, sqlite3.Error) as error:

                QMessageBox.warning(
                    dialog,
                    "Ошибка",
                    str(error)
                )

        self.create_dialog_buttons(
            dialog,
            layout,
            save
        )

        if dialog.exec() == QDialog.DialogCode.Accepted:

            self.notify_changed()

    # Просмотр остановок маршрута
    def view_route(self):

        route_id = self.selected_id(
            self.routes_table
        )

        if route_id is None:
            return

        stops = self.service.get_route_stops(
            route_id
        )

        text = "\n".join(
            f"{row['stop_order']}. {row['name']}"
            for row in stops
        )

        QMessageBox.information(
            self,
            "Остановки маршрута",
            text
        )

    # Добавление рейса
    def add_trip(self):

        dialog = QDialog(self)

        dialog.setWindowTitle("Создание рейса")

        dialog.resize(750, 500)

        layout = QVBoxLayout(dialog)

        form = QFormLayout()

        train_box = QComboBox()

        for train in self.service.get_trains():

            train_box.addItem(
                f"№{train['number']} — {train['train_type']}",
                train["id"]
            )

        route_box = QComboBox()

        for route in self.service.get_routes():

            route_box.addItem(
                route["name"],
                route["id"]
            )

        date_edit = QDateEdit()

        date_edit.setCalendarPopup(True)

        date_edit.setDate(self.trip_date.date())

        date_edit.setMinimumDate(
            QDate.currentDate()
        )

        form.addRow("Поезд:", train_box)
        form.addRow("Маршрут:", route_box)
        form.addRow("Дата:", date_edit)

        layout.addLayout(form)

        table = QTableWidget()

        table.setColumnCount(3)

        table.setHorizontalHeaderLabels([
            "Станция",
            "Прибытие",
            "Отправление"
        ])

        table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        layout.addWidget(
            QLabel(
                "Введите время в формате ЧЧ:ММ. "
                "Пустое поле оставьте на первой "
                "или конечной станции."
            )
        )

        layout.addWidget(table)

        current_stops = []

        def load_stops(*args):

            current_stops.clear()

            table.clearContents()

            route_id = route_box.currentData()

            if route_id is None:
                return

            current_stops.extend(
                self.service.get_route_stops(route_id)
            )

            table.setRowCount(len(current_stops))

            for index, station in enumerate(
                current_stops
            ):

                label = QLabel(station["name"])

                table.setCellWidget(
                    index, 0, label
                )

                table.setItem(
                    index, 1, QTableWidgetItem("")
                )

                table.setItem(
                    index, 2, QTableWidgetItem("")
                )

        route_box.currentIndexChanged.connect(
            load_stops
        )

        load_stops()

        def save():

            try:

                if train_box.currentData() is None:

                    raise ValueError(
                        "Сначала добавьте поезд."
                    )

                if route_box.currentData() is None:

                    raise ValueError(
                        "Сначала создайте маршрут."
                    )

                stops = []

                for index, station in enumerate(
                    current_stops
                ):

                    arrival = (
                        table.item(index, 1).text().strip()
                        or None
                    )

                    departure = (
                        table.item(index, 2).text().strip()
                        or None
                    )

                    stops.append((
                        station["id"],
                        arrival,
                        departure
                    ))

                self.service.add_trip(
                    train_box.currentData(),
                    route_box.currentData(),
                    date_edit.date().toPython(),
                    stops
                )

                dialog.accept()

            except (ValueError, sqlite3.Error) as error:

                QMessageBox.warning(
                    dialog,
                    "Ошибка",
                    str(error)
                )

        self.create_dialog_buttons(
            dialog,
            layout,
            save
        )

        if dialog.exec() == QDialog.DialogCode.Accepted:

            self.trip_date.setDate(date_edit.date())

            self.notify_changed()

    # Просмотр расписания рейса
    def view_trip(self):

        trip_id = self.selected_id(
            self.trips_table
        )

        if trip_id is None:
            return

        stops = self.service.get_trip_stops(
            trip_id
        )

        dialog = QDialog(self)

        dialog.setWindowTitle("Расписание рейса")

        dialog.resize(650, 400)

        layout = QVBoxLayout(dialog)

        table = self.create_table([
            "Станция",
            "Прибытие",
            "Отправление"
        ])

        self.fill_table(table, stops)

        layout.addWidget(table)

        close_button = QPushButton("Закрыть")

        close_button.clicked.connect(
            dialog.accept
        )

        layout.addWidget(close_button)

        dialog.exec()

    # Добавление пересадки
    def add_transfer(self):

        dialog = QDialog(self)

        dialog.setWindowTitle(
            "Настройка пересадки"
        )

        dialog.setMinimumWidth(500)

        layout = QVBoxLayout(dialog)

        form = QFormLayout()

        from_box = QComboBox()
        to_box = QComboBox()

        for station in self.service.get_stations():

            from_box.addItem(
                station["name"],
                station["id"]
            )

            to_box.addItem(
                station["name"],
                station["id"]
            )

        travel_time = QSpinBox()

        travel_time.setRange(0, 1440)
        travel_time.setValue(35)
        travel_time.setSuffix(" мин.")

        buffer_time = QSpinBox()

        buffer_time.setRange(0, 1440)
        buffer_time.setValue(15)
        buffer_time.setSuffix(" мин.")

        form.addRow("Откуда:", from_box)
        form.addRow("Куда:", to_box)
        form.addRow("Время переезда:", travel_time)
        form.addRow("Запас на посадку:", buffer_time)

        layout.addLayout(form)

        def save():

            try:

                self.service.save_transfer(
                    from_box.currentData(),
                    to_box.currentData(),
                    travel_time.value(),
                    buffer_time.value()
                )

                dialog.accept()

            except (ValueError, sqlite3.Error) as error:

                QMessageBox.warning(
                    dialog,
                    "Ошибка",
                    str(error)
                )

        self.create_dialog_buttons(
            dialog,
            layout,
            save
        )

        if dialog.exec() == QDialog.DialogCode.Accepted:

            self.notify_changed()

    # Подтверждение удаления
    def confirm_delete(self):

        answer = QMessageBox.question(
            self,
            "Удаление",
            "Удалить выбранную запись?",
            QMessageBox.StandardButton.Yes
            |
            QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        return answer == QMessageBox.StandardButton.Yes

    # Общий метод удаления
    def delete_record(self, table, delete_function):

        record_id = self.selected_id(table)

        if record_id is None:
            return

        if not self.confirm_delete():
            return

        try:

            delete_function(record_id)

            self.notify_changed()

        except (ValueError, sqlite3.Error) as error:

            QMessageBox.warning(
                self,
                "Ошибка",
                str(error)
            )

    def delete_route(self):

        self.delete_record(
            self.routes_table,
            self.service.delete_route
        )

    def delete_trip(self):

        self.delete_record(
            self.trips_table,
            self.service.delete_trip
        )

    def delete_transfer(self):

        self.delete_record(
            self.transfers_table,
            self.service.delete_transfer
        )