import math
import random

from parking_turtle.geometry import normalize_angle
from parking_turtle.parking_constants import (
    FIELD_MAX,
    FIELD_MIN,
    LANE_Y,
    SPOT_Y,
    START_DX,
    START_MAX_RADIUS,
    START_MIN_RADIUS,
)

LOOP_DT = 0.005
PATH_STEP = 0.025
PATH_POINTS = 100
S_CURVE_AMPLITUDE = 0.12

ARC_V = -1.25
ARC_W = -0.95
ARC_T1 = 0.44
ARC_T2 = 0.44

HEADING_LANE = 0.0


def integrate(x, y, theta, linear_x, angular_z, duration_sec):
    duration_sec = float(duration_sec)
    if duration_sec <= 0.0:
        return x, y, theta

    steps = max(1, int(duration_sec / LOOP_DT))
    dt = duration_sec / steps
    for _ in range(steps):
        x += linear_x * math.cos(theta) * dt
        y += linear_x * math.sin(theta) * dt
        theta = normalize_angle(theta + angular_z * dt)
    return x, y, theta


def build_park_segments(spot_x, spot_y=SPOT_Y):
    _ = float(spot_x) + START_DX, LANE_Y, float(spot_y)
    return [
        (ARC_V, ARC_W, ARC_T1),
        (ARC_V, -ARC_W, ARC_T2),
    ]


def random_parking_start(spot_x, spot_y=SPOT_Y):
    center_x = float(spot_x)
    center_y = float(spot_y)

    for _ in range(100):
        radius = random.uniform(START_MIN_RADIUS, START_MAX_RADIUS)
        angle = random.uniform(0.0, 2.0 * math.pi)
        start_x = center_x + radius * math.cos(angle)
        start_y = center_y + radius * math.sin(angle)

        if FIELD_MIN <= start_x <= FIELD_MAX and FIELD_MIN <= start_y <= FIELD_MAX:
            return start_x, start_y

    return center_x + START_DX, LANE_Y


def build_park_path(spot_x, spot_y=SPOT_Y, start_x=None, start_y=None):
    if start_x is None:
        start_x = float(spot_x) + START_DX
    if start_y is None:
        start_y = LANE_Y

    start_x = float(start_x)
    start_y = float(start_y)
    target_x = float(spot_x)
    target_y = float(spot_y)

    dx = target_x - start_x
    dy = target_y - start_y
    length = math.hypot(dx, dy)
    if length < 1e-9:
        return [(start_x, start_y), (target_x, target_y)]

    normal_x = -dy / length
    normal_y = dx / length
    amplitude = min(0.24, max(0.10, length * S_CURVE_AMPLITUDE))
    path = []

    for index in range(PATH_POINTS):
        ratio = index / (PATH_POINTS - 1)
        base_x = start_x + dx * ratio
        base_y = start_y + dy * ratio
        offset = amplitude * math.sin(2.0 * math.pi * ratio)
        path.append((
            base_x + normal_x * offset,
            base_y + normal_y * offset,
        ))

    path[0] = (start_x, start_y)
    path[-1] = (target_x, target_y)
    return path


def simulate_park_end(spot_x, spot_y=SPOT_Y):
    x, y = build_park_path(spot_x, spot_y)[-1]
    return x, y, HEADING_LANE


def park_position_error(spot_x, spot_y=SPOT_Y):
    x, y, _ = simulate_park_end(spot_x, spot_y)
    return math.hypot(x - float(spot_x), y - float(spot_y))
