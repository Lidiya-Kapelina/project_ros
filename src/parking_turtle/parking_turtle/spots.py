from parking_interfaces.msg import ParkingSpot

from parking_turtle.parking_constants import SPOT_COORDINATES

ALL_PARKING_SPOTS = [
    ParkingSpot(id=spot_id, x=x, y=y)
    for spot_id, x, y in SPOT_COORDINATES
]


def copy_spots(spots):
    result = []
    for spot in spots:
        copy = ParkingSpot()
        copy.id = spot.id
        copy.x = spot.x
        copy.y = spot.y
        result.append(copy)
    return result
