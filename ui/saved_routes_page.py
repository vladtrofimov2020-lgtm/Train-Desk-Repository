from PySide6.QtCore import Signal

from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
    QMessageBox
)


class SavedRoutesPage(QWidget):

    route_requested = Signal(str, str, str, str, str)

    def __init__(
        self,
        service,
        mode="favorites",
        parent=None
    ):

        super().__init__(parent)

        self.service = service
        self.mode = mode
        self.records = []

        self.create_interface()
        self.refresh()

    # Создание интерфейса
    def create_interface(self):

        layout = QVBoxLayout(self)

        layout.setContentsMargins(
            20, 20, 20, 20
        )

        layout.setSpacing(15)

        if self.mode == "favorites":

            title = QLabel(
                "★ Избранные маршруты"
            )

            description = QLabel(
                "Сохранённые направления "
                "для быстрого поиска"
            )

            headers = [
                "Откуда",
                "Куда"
            ]

        else:

            title = QLabel(
                "История поиска"
            )

            description = QLabel(
                "Последние поисковые запросы"
            )

            headers = [
                "Откуда",
                "Куда",
                "Дата",
                "Время",
                "Критерий",
                "Результатов"
            ]

        title.setObjectName("savedRoutesTitle")

        description.setObjectName(
            "savedRoutesDescription"
        )

        layout.addWidget(title)
        layout.addWidget(description)

        self.table = QTableWidget()

        self.table.setColumnCount(len(headers))

        self.table.setHorizontalHeaderLabels(
            headers
        )

        self.table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        self.table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )

        self.table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self.table.verticalHeader().hide()

        self.table.setAlternatingRowColors(True)

        self.table.cellDoubleClicked.connect(
            self.open_selected
        )

        layout.addWidget(self.table)

        self.info_label = QLabel()

        self.info_label.setObjectName(
            "savedRoutesDescription"
        )

        layout.addWidget(self.info_label)

        # Кнопки управления

        buttons = QHBoxLayout()

        open_button = QPushButton(
            "Найти маршрут"
        )

        open_button.setObjectName(
            "savedOpenButton"
        )

        delete_button = QPushButton(
            "Удалить"
        )

        refresh_button = QPushButton(
            "Обновить"
        )

        open_button.clicked.connect(
            self.open_selected
        )

        delete_button.clicked.connect(
            self.delete_selected
        )

        refresh_button.clicked.connect(
            self.refresh
        )

        buttons.addWidget(open_button)
        buttons.addWidget(delete_button)

        if self.mode == "history":

            clear_button = QPushButton(
                "Очистить историю"
            )

            clear_button.clicked.connect(
                self.clear_history
            )

            buttons.addWidget(clear_button)

        buttons.addStretch()

        buttons.addWidget(refresh_button)

        layout.addLayout(buttons)

    # Обновление таблицы
    def refresh(self):

        if self.mode == "favorites":

            self.records = self.service.get_favorites()

        else:

            self.records = self.service.get_history()

        self.table.clearContents()

        self.table.setRowCount(
            len(self.records)
        )

        criteria = {
            "earliest": "Раннее прибытие",
            "transfers": "Минимум пересадок",
            "duration": "Минимум времени",
            "comfort": "Комфорт"
        }

        for index, record in enumerate(self.records):

            if self.mode == "favorites":

                values = [
                    record["from_name"],
                    record["to_name"]
                ]

            else:

                values = [
                    record["from_name"],
                    record["to_name"],
                    record["search_date"],
                    record["search_time"],
                    criteria.get(
                        record["criterion"],
                        record["criterion"]
                    ),
                    record["result_count"]
                ]

            for column, value in enumerate(values):

                item = QTableWidgetItem(
                    str(value)
                )

                self.table.setItem(
                    index,
                    column,
                    item
                )

        self.info_label.setText(
            f"Всего записей: {len(self.records)}"
        )

    # Получение выбранной записи
    def get_selected(self):

        row = self.table.currentRow()

        if row < 0 or row >= len(self.records):

            QMessageBox.warning(
                self,
                "Внимание",
                "Выберите маршрут в таблице."
            )

            return None

        return self.records[row]

    # Открытие маршрута
    def open_selected(self, *args):

        record = self.get_selected()

        if record is None:
            return

        if self.mode == "favorites":

            self.route_requested.emit(
                record["from_name"],
                record["to_name"],
                "",
                "",
                "earliest"
            )

        else:

            self.route_requested.emit(
                record["from_name"],
                record["to_name"],
                record["search_date"],
                record["search_time"],
                record["criterion"]
            )

    # Удаление записи
    def delete_selected(self):

        record = self.get_selected()

        if record is None:
            return

        if self.mode == "favorites":

            self.service.delete_favorite(
                record["id"]
            )

        else:

            self.service.delete_history_record(
                record["id"]
            )

        self.refresh()

    # Очистка истории
    def clear_history(self):

        answer = QMessageBox.question(
            self,
            "Очистка истории",
            "Удалить всю историю поиска?",
            QMessageBox.StandardButton.Yes
            |
            QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if answer == QMessageBox.StandardButton.Yes:

            self.service.clear_history()

            self.refresh()