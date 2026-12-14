from providers.base_provider import BaseProvider

from services.schedule_service import ScheduleService

from services.alternative_routes import AlternativeRoutes


class LocalProvider(BaseProvider):

    def __init__(self, database):

        self.db = database

        self.schedule_service = ScheduleService(
            self.db
        )

        self.route_finder = AlternativeRoutes(
            self.db
        )

    def get_stations(self):

        return self.db.get_stations()

    def get_departures(
        self,
        station_name,
        selected_date=None
    ):

        return self.schedule_service.get_departures(
            station_name,
            selected_date
        )

    def find_routes(
        self,
        departure_station,
        arrival_station,
        start_time,
        limit=5,
        criterion="earliest"
    ):

        return self.route_finder.find_routes(
            departure_station,
            arrival_station,
            start_time,
            limit=limit,
            criterion=criterion
        )