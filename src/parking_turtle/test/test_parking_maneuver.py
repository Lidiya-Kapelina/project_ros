from parking_turtle.parking_maneuver import (
    ARC_T1,
    ARC_T2,
    ARC_V,
    ARC_W,
    build_park_path,
    build_park_segments,
    park_position_error,
    random_parking_start,
)
from parking_turtle.parking_constants import SPOT_COORDINATES


def test_build_park_segments_only_two_arcs():
    segments = build_park_segments(5.0)
    assert len(segments) == 2
    assert segments[0] == (ARC_V, ARC_W, ARC_T1)
    assert segments[1] == (ARC_V, -ARC_W, ARC_T2)


def test_same_segments_for_all_spots():
    ref = build_park_segments(2.0)
    for _spot_id, spot_x, _spot_y in SPOT_COORDINATES:
        assert build_park_segments(spot_x) == ref


def test_model_error_small_for_each_spot():
    for _spot_id, spot_x, spot_y in SPOT_COORDINATES:
        assert park_position_error(spot_x, spot_y) < 1e-9


def test_paths_differ_only_by_x_shift():
    path_2 = build_park_path(2.0)
    path_5 = build_park_path(5.0)
    path_8 = build_park_path(8.0)

    assert len(path_2) == len(path_5) == len(path_8)
    for (x2, y2), (x5, y5), (x8, y8) in zip(path_2, path_5, path_8):
        assert abs((x5 - x2) - 3.0) < 1e-9
        assert abs((x8 - x5) - 3.0) < 1e-9
        assert abs(y2 - y5) < 1e-9
        assert abs(y5 - y8) < 1e-9


def test_random_parking_start_is_in_radius_ring():
    for _spot_id, spot_x, spot_y in SPOT_COORDINATES:
        start_x, start_y = random_parking_start(spot_x, spot_y)
        radius = ((start_x - spot_x) ** 2 + (start_y - spot_y) ** 2) ** 0.5
        assert 1.0 <= radius <= 2.0


def test_build_park_path_accepts_custom_start():
    path = build_park_path(5.0, 8.0, start_x=6.5, start_y=7.75)
    assert path[0] == (6.5, 7.75)
    assert path[-1] == (5.0, 8.0)
