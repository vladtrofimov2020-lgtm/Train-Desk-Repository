PRAGMA foreign_keys = ON;

-- Города
CREATE TABLE IF NOT EXISTS cities (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);

-- Железнодорожные станции и вокзалы
CREATE TABLE IF NOT EXISTS stations (
    id INTEGER PRIMARY KEY,
    city_id INTEGER NOT NULL,
    name TEXT NOT NULL,

    UNIQUE (city_id, name),

    FOREIGN KEY (city_id)
        REFERENCES cities(id)
);

-- Поезда
CREATE TABLE IF NOT EXISTS trains (
    id INTEGER PRIMARY KEY,
    number TEXT NOT NULL UNIQUE,
    train_type TEXT NOT NULL
);

-- Маршруты
CREATE TABLE IF NOT EXISTS routes (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL
);

-- Последовательность станций маршрута
CREATE TABLE IF NOT EXISTS route_stops (
    route_id INTEGER NOT NULL,
    station_id INTEGER NOT NULL,
    stop_order INTEGER NOT NULL,

    PRIMARY KEY (route_id, stop_order),

    FOREIGN KEY (route_id)
        REFERENCES routes(id),

    FOREIGN KEY (station_id)
        REFERENCES stations(id)
);

-- Конкретные рейсы поездов
CREATE TABLE IF NOT EXISTS trips (
    id INTEGER PRIMARY KEY,
    train_id INTEGER NOT NULL,
    route_id INTEGER NOT NULL,
    trip_date TEXT NOT NULL,

    FOREIGN KEY (train_id)
        REFERENCES trains(id),

    FOREIGN KEY (route_id)
        REFERENCES routes(id)
);

-- Расписание остановок конкретного рейса
CREATE TABLE IF NOT EXISTS trip_stops (
    id INTEGER PRIMARY KEY,
    trip_id INTEGER NOT NULL,
    station_id INTEGER NOT NULL,
    stop_order INTEGER NOT NULL,

    arrival_time TEXT,
    departure_time TEXT,

    UNIQUE (trip_id, stop_order),

    FOREIGN KEY (trip_id)
        REFERENCES trips(id),

    FOREIGN KEY (station_id)
        REFERENCES stations(id)
);

-- Правила пересадки между станциями
CREATE TABLE IF NOT EXISTS transfers (
    id INTEGER PRIMARY KEY,
    from_station_id INTEGER NOT NULL,
    to_station_id INTEGER NOT NULL,

    travel_minutes INTEGER NOT NULL
        CHECK (travel_minutes >= 0),

    buffer_minutes INTEGER NOT NULL DEFAULT 15
        CHECK (buffer_minutes >= 0),

    UNIQUE (from_station_id, to_station_id),

    FOREIGN KEY (from_station_id)
        REFERENCES stations(id),

    FOREIGN KEY (to_station_id)
        REFERENCES stations(id)
);

-- Индексы для ускорения поиска
CREATE INDEX IF NOT EXISTS idx_trip_stops_station
ON trip_stops(station_id);

CREATE INDEX IF NOT EXISTS idx_trip_stops_departure
ON trip_stops(departure_time);

CREATE INDEX IF NOT EXISTS idx_trips_date
ON trips(trip_date);

-- ==========================================
-- Избранные маршруты
-- ==========================================

CREATE TABLE IF NOT EXISTS favorites (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    from_station_id INTEGER NOT NULL,

    to_station_id INTEGER NOT NULL,

    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (from_station_id)
        REFERENCES stations(id)
        ON DELETE CASCADE,

    FOREIGN KEY (to_station_id)
        REFERENCES stations(id)
        ON DELETE CASCADE,

    UNIQUE (from_station_id, to_station_id),

    CHECK (from_station_id != to_station_id)
);


-- ==========================================
-- История поиска
-- ==========================================

CREATE TABLE IF NOT EXISTS search_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    from_station_id INTEGER NOT NULL,

    to_station_id INTEGER NOT NULL,

    search_date TEXT NOT NULL,

    search_time TEXT NOT NULL,

    criterion TEXT NOT NULL,

    result_count INTEGER NOT NULL DEFAULT 0,

    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (from_station_id)
        REFERENCES stations(id)
        ON DELETE CASCADE,

    FOREIGN KEY (to_station_id)
        REFERENCES stations(id)
        ON DELETE CASCADE
);


CREATE INDEX IF NOT EXISTS idx_history_created
ON search_history(created_at);