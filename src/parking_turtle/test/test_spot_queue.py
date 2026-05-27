from parking_interfaces.msg import ParkingSpot
from parking_turtle.spot_queue import find_nearest_spot, refill_available, remove_spot


def _spot(spot_id, x, y):
    msg = ParkingSpot()
    msg.id = spot_id
    msg.x = x
    msg.y = y
    return msg


def test_find_nearest_spot():
    spots = [_spot(0, 2.0, 8.0), _spot(1, 5.0, 8.0), _spot(2, 8.0, 8.0)]
    nearest, dist = find_nearest_spot(4.0, 5.0, spots)
    assert nearest.id == 1
    assert dist > 0.0


def test_find_nearest_empty_list():
    nearest, dist = find_nearest_spot(0.0, 0.0, [])
    assert nearest is None
    assert dist == 0.0


def test_remove_spot():
    spots = [_spot(0, 2.0, 8.0), _spot(1, 5.0, 8.0)]
    left = remove_spot(spots, 0)
    assert len(left) == 1
    assert left[0].id == 1


def test_refill_available():
    all_spots = [_spot(0, 2.0, 8.0), _spot(1, 5.0, 8.0), _spot(2, 8.0, 8.0)]
    refilled = refill_available(all_spots, last_visited_id=2)
    assert len(refilled) == 2
    assert {s.id for s in refilled} == {0, 1}
