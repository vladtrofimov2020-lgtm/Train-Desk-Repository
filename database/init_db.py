from database.database import Database


def main():

    db = Database()

    db.initialize()

    print("\nСписок железнодорожных станций:")
    print("=" * 60)

    stations = db.get_stations()

    for station in stations:

        print(
            f"ID: {station['id']} | "
            f"{station['name']} | "
            f"Город: {station['city']}"
        )

    print("=" * 60)

    print(f"Всего станций: {len(stations)}")


if __name__ == "__main__":
    main()