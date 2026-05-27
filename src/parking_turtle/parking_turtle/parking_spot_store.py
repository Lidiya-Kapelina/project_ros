from parking_turtle.geometry import distance
from parking_turtle.spot_queue import refill_available, remove_spot
from parking_turtle.spots import copy_spots


class ParkingSpotStore:

    def __init__(self, all_spots):
        self._all_spots = all_spots
        self._available = copy_spots(all_spots)
        self._last_visited_id = None

    def take_nearest(self, turtle_x, turtle_y):
        if not self._available:
            self._available = refill_available(
                self._all_spots, self._last_visited_id)

        if not self._available:
            return None, 0.0

        next_spot = self._available[0]
        dist = distance(turtle_x, turtle_y, next_spot.x, next_spot.y)
        self._available = remove_spot(self._available, next_spot.id)
        return next_spot, dist

    def mark_released(self, spot_id):
        self._last_visited_id = spot_id

    @property
    def available_ids(self):
        return [spot.id for spot in self._available]
