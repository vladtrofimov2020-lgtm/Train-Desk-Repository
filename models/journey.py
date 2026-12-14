from dataclasses import dataclass, field

from models.journey_leg import JourneyLeg


@dataclass
class Journey:

    legs: list[JourneyLeg] = field(
        default_factory=list
    )

    @property
    def departure_time(self):

        return self.legs[0].departure_time

    @property
    def arrival_time(self):

        return self.legs[-1].arrival_time

    @property
    def duration_minutes(self):

        duration = (
            self.arrival_time - self.departure_time
        )

        return int(duration.total_seconds() / 60)

    @property
    def train_count(self):

        return sum(
            1
            for leg in self.legs
            if leg.leg_type == "train"
        )

    @property
    def transfer_count(self):

        return max(0, self.train_count - 1)