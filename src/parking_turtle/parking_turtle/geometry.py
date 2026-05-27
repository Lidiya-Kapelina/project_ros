import math


def distance(x1, y1, x2, y2):
    return math.hypot(x2 - x1, y2 - y1)


def normalize_angle(angle):
    while angle > math.pi:
        angle -= 2.0 * math.pi
    while angle < -math.pi:
        angle += 2.0 * math.pi
    return angle


def angle_to_point(from_x, from_y, to_x, to_y):
    return math.atan2(to_y - from_y, to_x - from_x)
