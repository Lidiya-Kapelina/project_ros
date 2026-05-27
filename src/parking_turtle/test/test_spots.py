from parking_turtle.parking_constants import LANE_Y, PARK_SPACING, START_DX, parking_start_xy
from parking_turtle.spots import ALL_PARKING_SPOTS, copy_spots


def test_all_parking_spots_count():
    assert len(ALL_PARKING_SPOTS) == 3


def test_parking_coordinates():
    coords = {(s.x, s.y) for s in ALL_PARKING_SPOTS}
    assert coords == {(2.0, 8.0), (5.0, 8.0), (8.0, 8.0)}


def test_copy_spots_is_independent():
    copy = copy_spots(ALL_PARKING_SPOTS)
    copy[0].x = 999.0
    assert ALL_PARKING_SPOTS[0].x == 2.0


def test_park_spacing():
    xs = sorted(s.x for s in ALL_PARKING_SPOTS)
    assert xs[1] - xs[0] == PARK_SPACING
    assert xs[2] - xs[1] == PARK_SPACING


def test_parking_start_xy():
    assert parking_start_xy(2.0) == (2.0 + START_DX, LANE_Y)
    assert parking_start_xy(5.0) == (5.0 + START_DX, LANE_Y)
    assert parking_start_xy(8.0) == (8.0 + START_DX, LANE_Y)
