import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication
from ui.main_window import MainWindow
from database.database import Database


def main():

    # Создание графического приложения
    app = QApplication(sys.argv)

    # Определение корневой папки проекта
    base_dir = Path(__file__).resolve().parent

    # Путь к файлу оформления
    style_path = base_dir / "resources" / "styles.qss"

    # Загрузка оформления приложения
    if style_path.exists():
        app.setStyleSheet(
            style_path.read_text(encoding="utf-8")
        )

    # Подключение к базе данных
    db = Database()

    # Создание таблиц и загрузка начальных данных
    db.initialize()

    # Создание главного окна
    window = MainWindow()

    # Отображение главного окна
    window.show()

    # Запуск приложения
    sys.exit(app.exec())


if __name__ == "__main__":
    main()