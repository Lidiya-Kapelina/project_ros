import math

from parking_turtle.geometry import angle_to_point, distance, normalize_angle


def test_distance():
    assert distance(0.0, 0.0, 3.0, 4.0) == 5.0


def test_normalize_angle():
    assert abs(normalize_angle(3.0 * math.pi) - math.pi) < 1e-6
    assert abs(normalize_angle(-3.0 * math.pi) + math.pi) < 1e-6


def test_angle_to_point_east():
    assert abs(angle_to_point(0.0, 0.0, 5.0, 0.0)) < 1e-6


def test_angle_to_point_north():
    assert abs(angle_to_point(0.0, 0.0, 0.0, 5.0) - math.pi / 2) < 1e-6
