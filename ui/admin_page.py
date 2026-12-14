import sqlite3

from PySide6.QtCore import Signal

from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QFrame,
    QVBoxLayout,
    QHBoxLayout,
    QTabWidget,
    QTableWidget,
    QTableWidgetItem,
    QPushButton,
    QLineEdit,
    QHeaderView,
    QAbstractItemView,
    QMessageBox,
    QDialog,
    QFormLayout,
    QComboBox,
    QDialogButtonBox
)

from services.admin_service import AdminService
from ui.timetable_admin_page import TimetableAdminPage


class AdminPage(QWidget):

    data_changed = Signal()

    def __init__(self, database, parent=None):

        super().__init__(parent)

        self.service = AdminService(database)

        self.tables = {}
        self.stat_labels = {}
        self.search_fields = {}

        self.create_interface()

        self.refresh_all()

    # ===================================
    # Создание интерфейса
    # ===================================

    def create_interface(self):

        layout = QVBoxLayout(self)

        layout.setContentsMargins(
            20, 20, 20, 20
        )

        layout.setSpacing(15)

        title = QLabel(
            "Панель администратора"
        )

        title.setObjectName("adminTitle")

        layout.addWidget(title)

        description = QLabel(
            "Управление справочниками "
            "и данными Train Desk"
        )

        description.setObjectName(
            "adminDescription"
        )

        layout.addWidget(description)

        # Карточки статистики

        statistics_layout = QHBoxLayout()

        statistics = [
            ("cities", "Города"),
            ("stations", "Станции"),
            ("trains", "Поезда"),
            ("routes", "Маршруты"),
            ("trips", "Рейсы")
        ]

        for key, name in statistics:

            card = self.create_stat_card(
                key,
                name
            )

            statistics_layout.addWidget(
                card
            )

        layout.addLayout(statistics_layout)

        # Вкладки администратора

        self.tabs = QTabWidget()

        self.tabs.setObjectName(
            "adminTabs"
        )

        self.tabs.addTab(
            self.create_table_page(
                "cities",
                ["ID", "Название города"]
            ),
            "Города"
        )

        self.tabs.addTab(
            self.create_table_page(
                "stations",
                ["ID", "Станция", "Город"]
            ),
            "Станции"
        )

        self.tabs.addTab(
            self.create_table_page(
                "trains",
                ["ID", "Номер", "Тип поезда"]
            ),
            "Поезда"
        )

        # Редактор маршрутов и расписания
        self.timetable_page = TimetableAdminPage(
            self.service.db
        )

        self.timetable_page.data_changed.connect(
            self.refresh_all
        )

        self.timetable_page.data_changed.connect(
            self.data_changed.emit
        )

        self.tabs.addTab(
            self.timetable_page,
            "Расписание и маршруты"
        )

        layout.addWidget(self.tabs)

    # ===================================
    # Карточка статистики
    # ===================================

    def create_stat_card(self, key, title):

        card = QFrame()

        card.setObjectName("adminStatCard")

        layout = QVBoxLayout(card)

        name = QLabel(title)

        name.setObjectName("adminStatTitle")

        value = QLabel("0")

        value.setObjectName("adminStatValue")

        self.stat_labels[key] = value

        layout.addWidget(name)
        layout.addWidget(value)

        return card

    # ===================================
    # Создание таблиц
    # ===================================

    def create_table_page(self, entity, headers):

        page = QWidget()

        layout = QVBoxLayout(page)

        # Строка поиска

        search = QLineEdit()

        search.setPlaceholderText(
            "Поиск по таблице..."
        )

        self.search_fields[entity] = search

        search.textChanged.connect(
            lambda text: self.filter_table(
                entity,
                text
            )
        )

        layout.addWidget(search)

        # Таблица

        table = QTableWidget()

        table.setColumnCount(len(headers))

        table.setHorizontalHeaderLabels(
            headers
        )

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

        table.verticalHeader().setVisible(
            False
        )

        table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        table.horizontalHeader().setSectionResizeMode(
            0,
            QHeaderView.ResizeMode.ResizeToContents
        )

        self.tables[entity] = table

        layout.addWidget(table)

        # Кнопки управления

        buttons = QHBoxLayout()

        add_button = QPushButton(
            "+ Добавить"
        )

        edit_button = QPushButton(
            "Редактировать"
        )

        delete_button = QPushButton(
            "Удалить"
        )

        refresh_button = QPushButton(
            "Обновить"
        )

        add_button.setObjectName(
            "adminAddButton"
        )

        delete_button.setObjectName(
            "adminDeleteButton"
        )

        add_button.clicked.connect(
            lambda: self.open_editor(entity)
        )

        edit_button.clicked.connect(
            lambda: self.edit_selected(entity)
        )

        delete_button.clicked.connect(
            lambda: self.delete_selected(entity)
        )

        refresh_button.clicked.connect(
            self.refresh_all
        )

        buttons.addWidget(add_button)
        buttons.addWidget(edit_button)
        buttons.addWidget(delete_button)

        buttons.addStretch()

        buttons.addWidget(refresh_button)

        layout.addLayout(buttons)

        return page

    # ===================================
    # Загрузка данных
    # ===================================

    def refresh_all(self):

        statistics = (
            self.service.get_statistics()
        )

        for key, label in self.stat_labels.items():

            label.setText(
                str(statistics.get(key, 0))
            )

        self.fill_table(
            "cities",
            self.service.get_cities()
        )

        self.fill_table(
            "stations",
            self.service.get_stations()
        )

        self.fill_table(
            "trains",
            self.service.get_trains()
        )

        for entity, field in self.search_fields.items():

            self.filter_table(
                entity,
                field.text()
            )

    def fill_table(self, entity, rows):

        table = self.tables[entity]

        table.clearContents()

        table.setRowCount(len(rows))

        for row_index, row in enumerate(rows):

            for column_index in range(
                table.columnCount()
            ):

                item = QTableWidgetItem(
                    str(row[column_index])
                )

                table.setItem(
                    row_index,
                    column_index,
                    item
                )

    # ===================================
    # Поиск по таблице
    # ===================================

    def filter_table(self, entity, text):

        table = self.tables[entity]

        text = text.strip().casefold()

        for row in range(table.rowCount()):

            found = False

            for column in range(
                table.columnCount()
            ):

                item = table.item(
                    row,
                    column
                )

                if item and text in item.text().casefold():

                    found = True
                    break

            table.setRowHidden(
                row,
                not found
            )

    # ===================================
    # Получение выбранной записи
    # ===================================

    def get_selected_id(self, entity):

        table = self.tables[entity]

        selected = table.selectedItems()

        if not selected:

            QMessageBox.warning(
                self,
                "Внимание",
                "Выберите запись в таблице."
            )

            return None

        row = selected[0].row()

        return int(
            table.item(row, 0).text()
        )

    def get_entity_rows(self, entity):

        if entity == "cities":

            return self.service.get_cities()

        if entity == "stations":

            return self.service.get_stations()

        return self.service.get_trains()

    # ===================================
    # Редактирование выбранной записи
    # ===================================

    def edit_selected(self, entity):

        record_id = self.get_selected_id(
            entity
        )

        if record_id is None:
            return

        self.open_editor(
            entity,
            record_id
        )

    # ===================================
    # Окно добавления и редактирования
    # ===================================

    def open_editor(
        self,
        entity,
        record_id=None
    ):

        record = None

        if record_id is not None:

            for row in self.get_entity_rows(entity):

                if row["id"] == record_id:

                    record = row
                    break

            if record is None:

                QMessageBox.warning(
                    self,
                    "Ошибка",
                    "Запись не найдена."
                )

                return

        dialog = QDialog(self)

        dialog.setWindowTitle(
            "Редактирование записи"
            if record is not None
            else "Добавление записи"
        )

        dialog.setMinimumWidth(420)

        layout = QVBoxLayout(dialog)

        form = QFormLayout()

        name_edit = QLineEdit()

        city_box = None
        type_box = None

        # Поля города

        if entity == "cities":

            form.addRow(
                "Название города:",
                name_edit
            )

            if record is not None:

                name_edit.setText(
                    record["name"]
                )

        # Поля станции

        elif entity == "stations":

            form.addRow(
                "Название станции:",
                name_edit
            )

            city_box = QComboBox()

            for city in self.service.get_cities():

                city_box.addItem(
                    city["name"],
                    city["id"]
                )

            form.addRow(
                "Город:",
                city_box
            )

            if record is not None:

                name_edit.setText(
                    record["name"]
                )

                city_box.setCurrentIndex(
                    city_box.findData(
                        record["city_id"]
                    )
                )

        # Поля поезда

        elif entity == "trains":

            form.addRow(
                "Номер поезда:",
                name_edit
            )

            type_box = QComboBox()

            type_box.setEditable(True)

            type_box.addItems([
                "Электричка",
                "Ласточка",
                "Экспресс",
                "Пригородный поезд"
            ])

            form.addRow(
                "Тип поезда:",
                type_box
            )

            if record is not None:

                name_edit.setText(
                    record["number"]
                )

                type_box.setCurrentText(
                    record["train_type"]
                )

        layout.addLayout(form)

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

        layout.addWidget(buttons)

        # Сохранение записи

        def save():

            try:

                name = name_edit.text()

                if entity == "cities":

                    if record_id is None:

                        self.service.add_city(name)

                    else:

                        self.service.update_city(
                            record_id,
                            name
                        )

                elif entity == "stations":

                    city_id = city_box.currentData()

                    if city_id is None:

                        raise ValueError(
                            "Сначала добавьте город."
                        )

                    if record_id is None:

                        self.service.add_station(
                            name,
                            city_id
                        )

                    else:

                        self.service.update_station(
                            record_id,
                            name,
                            city_id
                        )

                elif entity == "trains":

                    train_type = (
                        type_box.currentText()
                    )

                    if record_id is None:

                        self.service.add_train(
                            name,
                            train_type
                        )

                    else:

                        self.service.update_train(
                            record_id,
                            name,
                            train_type
                        )

                dialog.accept()

            except ValueError as error:

                QMessageBox.warning(
                    dialog,
                    "Ошибка",
                    str(error)
                )

            except sqlite3.IntegrityError:

                QMessageBox.warning(
                    dialog,
                    "Ошибка базы данных",
                    "Такая запись уже существует "
                    "или нарушены связи между данными."
                )

            except sqlite3.Error as error:

                QMessageBox.critical(
                    dialog,
                    "Ошибка базы данных",
                    str(error)
                )

        buttons.accepted.connect(save)

        buttons.rejected.connect(
            dialog.reject
        )

        if dialog.exec() == QDialog.DialogCode.Accepted:

            self.refresh_all()

            self.data_changed.emit()

    # ===================================
    # Удаление записи
    # ===================================

    def delete_selected(self, entity):

        record_id = self.get_selected_id(
            entity
        )

        if record_id is None:
            return

        answer = QMessageBox.question(
            self,
            "Подтверждение удаления",
            "Вы действительно хотите "
            "удалить выбранную запись?",
            QMessageBox.StandardButton.Yes
            |
            QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if answer != QMessageBox.StandardButton.Yes:

            return

        try:

            if entity == "cities":

                self.service.delete_city(
                    record_id
                )

            elif entity == "stations":

                self.service.delete_station(
                    record_id
                )

            elif entity == "trains":

                self.service.delete_train(
                    record_id
                )

            self.refresh_all()

            self.data_changed.emit()

        except (ValueError, sqlite3.Error) as error:

            QMessageBox.warning(
                self,
                "Удаление невозможно",
                str(error)
            )