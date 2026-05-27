from parking_interfaces.msg import ParkingSpot
from parking_turtle.parking_spot_store import ParkingSpotStore


def _spot(spot_id, x, y):
    msg = ParkingSpot()
    msg.id = spot_id
    msg.x = x
    msg.y = y
    return msg


def test_store_gives_next_spot_in_circle_and_removes():
    all_spots = [_spot(0, 2.0, 8.0), _spot(1, 5.0, 8.0), _spot(2, 8.0, 8.0)]
    store = ParkingSpotStore(all_spots)

    nearest, _ = store.take_nearest(4.0, 5.0)
    assert nearest.id == 0
    assert 0 not in store.available_ids


def test_store_refills_after_three_visits():
    all_spots = [_spot(0, 2.0, 8.0), _spot(1, 5.0, 8.0), _spot(2, 8.0, 8.0)]
    store = ParkingSpotStore(all_spots)

    store.take_nearest(5.5, 5.5)
    store.mark_released(0)

    store.take_nearest(5.5, 5.5)
    store.mark_released(1)

    store.take_nearest(5.5, 5.5)
    store.mark_released(2)

    nearest, _ = store.take_nearest(5.5, 5.5)
    assert nearest is not None
    assert len(store.available_ids) == 1
