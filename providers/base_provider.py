from abc import ABC, abstractmethod


class BaseProvider(ABC):

    @abstractmethod
    def get_stations(self):
        pass

    @abstractmethod
    def get_departures(
        self,
        station_name,
        selected_date=None
    ):
        pass

    @abstractmethod
    def find_routes(
        self,
        departure_station,
        arrival_station,
        start_time,
        limit=5,
        criterion="earliest"
    ):
        pass