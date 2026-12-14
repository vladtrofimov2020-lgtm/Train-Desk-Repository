-- Добавление городов
INSERT OR IGNORE INTO cities (id, name)
VALUES
    (1, 'Обнинск'),
    (2, 'Москва'),
    (3, 'Тверь'),
    (4, 'Калуга'),
    (5, 'Малоярославец'),
    (6, 'Химки'),
    (7, 'Клин');

-- Добавление железнодорожных станций
INSERT OR IGNORE INTO stations (id, city_id, name)
VALUES
    (1, 1, 'Обнинское'),
    (2, 2, 'Москва — Киевский вокзал'),
    (3, 2, 'Москва — Ленинградский вокзал'),
    (4, 3, 'Тверь'),
    (5, 4, 'Калуга-1'),
    (6, 5, 'Малоярославец'),
    (7, 6, 'Химки'),
    (8, 2, 'Крюково'),
    (9, 7, 'Клин'),
    (10, 2, 'Москва — Курский вокзал');

-- Добавление поездов
INSERT OR IGNORE INTO trains (id, number, train_type)
VALUES
    (1, '6302', 'Электричка'),
    (2, '6304', 'Электричка'),
    (3, '6602', 'Электричка'),
    (4, '7102', 'Ласточка');

-- Добавление маршрутов
INSERT OR IGNORE INTO routes (id, name)
VALUES
    (1, 'Обнинское — Москва'),
    (2, 'Москва — Тверь');

-- Остановки первого маршрута
INSERT OR IGNORE INTO route_stops
(route_id, station_id, stop_order)
VALUES
    (1, 1, 1),
    (1, 2, 2);

-- Остановки второго маршрута
INSERT OR IGNORE INTO route_stops
(route_id, station_id, stop_order)
VALUES
    (2, 3, 1),
    (2, 7, 2),
    (2, 8, 3),
    (2, 9, 4),
    (2, 4, 5);

-- Правила пересадки между вокзалами
INSERT OR IGNORE INTO transfers
(id, from_station_id, to_station_id,
 travel_minutes, buffer_minutes)
VALUES
    (1, 2, 3, 35, 15),
    (2, 3, 2, 35, 15),
    (3, 2, 2, 0, 15),
    (4, 3, 3, 0, 15);
-- Создание учебных рейсов на текущую дату

INSERT INTO trips (train_id, route_id, trip_date)
SELECT 1, 1, DATE('now', 'localtime')
WHERE NOT EXISTS (
    SELECT 1 FROM trips
    WHERE train_id = 1
    AND route_id = 1
    AND trip_date = DATE('now', 'localtime')
);

INSERT INTO trips (train_id, route_id, trip_date)
SELECT 2, 1, DATE('now', 'localtime')
WHERE NOT EXISTS (
    SELECT 1 FROM trips
    WHERE train_id = 2
    AND route_id = 1
    AND trip_date = DATE('now', 'localtime')
);

INSERT INTO trips (train_id, route_id, trip_date)
SELECT 3, 2, DATE('now', 'localtime')
WHERE NOT EXISTS (
    SELECT 1 FROM trips
    WHERE train_id = 3
    AND route_id = 2
    AND trip_date = DATE('now', 'localtime')
);

INSERT INTO trips (train_id, route_id, trip_date)
SELECT 4, 2, DATE('now', 'localtime')
WHERE NOT EXISTS (
    SELECT 1 FROM trips
    WHERE train_id = 4
    AND route_id = 2
    AND trip_date = DATE('now', 'localtime')
);


-- Учебное расписание остановок

INSERT OR IGNORE INTO trip_stops (
    trip_id,
    station_id,
    stop_order,
    arrival_time,
    departure_time
)
SELECT
    trips.id,
    timetable.station_id,
    timetable.stop_order,
    timetable.arrival_time,
    timetable.departure_time

FROM trips

JOIN (
    SELECT
        1 AS train_id,
        1 AS station_id,
        1 AS stop_order,
        NULL AS arrival_time,
        '08:20' AS departure_time

    UNION ALL SELECT 1, 2, 2, '09:50', NULL

    UNION ALL SELECT 2, 1, 1, NULL, '19:30'
    UNION ALL SELECT 2, 2, 2, '21:00', NULL

    UNION ALL SELECT 3, 3, 1, NULL, '10:50'
    UNION ALL SELECT 3, 7, 2, '11:10', '11:12'
    UNION ALL SELECT 3, 8, 3, '11:30', '11:32'
    UNION ALL SELECT 3, 9, 4, '12:00', '12:02'
    UNION ALL SELECT 3, 4, 5, '12:45', NULL

    UNION ALL SELECT 4, 3, 1, NULL, '11:20'
    UNION ALL SELECT 4, 7, 2, '11:32', '11:33'
    UNION ALL SELECT 4, 8, 3, '11:45', '11:46'
    UNION ALL SELECT 4, 9, 4, '12:00', '12:01'
    UNION ALL SELECT 4, 4, 5, '12:30', NULL

) AS timetable

ON trips.train_id = timetable.train_id

WHERE trips.trip_date = DATE('now', 'localtime')
AND trips.route_id = CASE
    WHEN timetable.train_id IN (1, 2) THEN 1
    ELSE 2
END;   