import os


class Config:

    # Название приложения
    APP_NAME = "Train Desk"

    # Версия приложения
    APP_VERSION = "0.5.0"

    # Источник расписания
    DATA_SOURCE = "local"

    # Горизонт учебного расписания
    SCHEDULE_DAYS = 30

    # Максимальное количество вариантов поездки
    MAX_ROUTES = 5

    # Максимальное время ожидания ответа API
    API_TIMEOUT = 15

    # Ключ внешнего API
    API_KEY = os.getenv("TRAIN_DESK_API_KEY", "")