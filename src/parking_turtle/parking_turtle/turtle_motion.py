import math
import time

from geometry_msgs.msg import Twist
from turtlesim.srv import TeleportAbsolute

from parking_turtle.geometry import angle_to_point, distance, normalize_angle
from parking_turtle.parking_constants import LANE_Y, parking_start_xy
from parking_turtle.parking_maneuver import build_park_path, random_parking_start

MAX_ANGULAR_SPEED = 3.5
ANGULAR_KP = 5.0
LANE_SPEED = 1.0

APPROACH_TOLERANCE = 0.04
ANGLE_TOLERANCE = 0.05
START_TOLERANCE = 0.012
START_ANGLE_TOLERANCE = 0.012
LANE_Y_KP = 2.2
LOOP_DT = 0.005
PATH_TOLERANCE = 0.012
FINAL_TOLERANCE = 0.004
PATH_SPEED = 0.9
PATH_MIN_SPEED = 0.12
FINAL_MIN_SPEED = 0.06
HEADING_LANE = 0.0
HEADING_NORTH = math.pi / 2.0


class TurtleMotion:

    def __init__(self, node, cmd_pub, get_pose):
        self._node = node
        self._cmd_pub = cmd_pub
        self._get_pose = get_pose
        self._park_path = []
        self._park_start = None
        self._teleport_client = node.create_client(
            TeleportAbsolute, '/turtle1/teleport_absolute'
        )

    def stop(self):
        self._cmd_pub.publish(Twist())

    @staticmethod
    def _clamp(value, low, high):
        return max(low, min(high, value))

    def _teleport_to(self, x, y, theta=HEADING_LANE):
        if not self._teleport_client.wait_for_service(timeout_sec=2.0):
            raise RuntimeError('Сервис /turtle1/teleport_absolute недоступен')

        request = TeleportAbsolute.Request()
        request.x = float(x)
        request.y = float(y)
        request.theta = float(theta)

        future = self._teleport_client.call_async(request)
        deadline = time.monotonic() + 3.0
        while not future.done() and time.monotonic() < deadline:
            time.sleep(LOOP_DT)

        if not future.done():
            raise RuntimeError('Таймаут teleport_absolute')

        self.stop()
        pose_deadline = time.monotonic() + 1.0
        while time.monotonic() < pose_deadline:
            pose = self._get_pose()
            if pose is not None and distance(pose.x, pose.y, x, y) < START_TOLERANCE:
                break
            time.sleep(LOOP_DT)

    def rotate_to(self, target_theta, tolerance=ANGLE_TOLERANCE):
        while True:
            pose = self._get_pose()
            if pose is None:
                time.sleep(LOOP_DT)
                continue

            diff = normalize_angle(target_theta - pose.theta)
            if abs(diff) < tolerance:
                self.stop()
                return

            twist = Twist()
            twist.angular.z = float(
                max(-MAX_ANGULAR_SPEED, min(MAX_ANGULAR_SPEED, ANGULAR_KP * diff))
            )
            self._cmd_pub.publish(twist)
            time.sleep(LOOP_DT)

    def _drive_to_lane_y(self, lane_y):
        pose = self._get_pose()
        if pose is None or abs(pose.y - lane_y) < START_TOLERANCE:
            return

        heading = HEADING_NORTH if pose.y < lane_y else -HEADING_NORTH
        self.rotate_to(heading, START_ANGLE_TOLERANCE)

        while True:
            pose = self._get_pose()
            if pose is None:
                time.sleep(LOOP_DT)
                continue

            dy = lane_y - pose.y
            if abs(dy) < START_TOLERANCE:
                break

            speed = self._clamp(abs(dy) * 1.5, 0.22, LANE_SPEED)
            twist = Twist()
            twist.linear.x = float(speed)
            twist.angular.z = float(
                self._clamp(ANGULAR_KP * normalize_angle(heading - pose.theta), -1.0, 1.0)
            )
            self._cmd_pub.publish(twist)
            time.sleep(LOOP_DT)
        self.stop()

    def _drive_lane_x(self, target_x, lane_y):
        self.rotate_to(HEADING_LANE, START_ANGLE_TOLERANCE)
        pose = self._get_pose()
        if pose is None:
            return

        while True:
            pose = self._get_pose()
            if pose is None:
                time.sleep(LOOP_DT)
                continue

            dx = target_x - pose.x
            if abs(dx) < START_TOLERANCE:
                break

            direction = 1.0 if dx > 0.0 else -1.0
            speed = self._clamp(abs(dx) * 1.5, 0.22, LANE_SPEED)
            heading_error = normalize_angle(HEADING_LANE - pose.theta)
            lane_error = lane_y - pose.y

            twist = Twist()
            twist.linear.x = float(direction * speed)
            twist.angular.z = float(
                self._clamp(
                    ANGULAR_KP * heading_error + LANE_Y_KP * lane_error * direction,
                    -1.0,
                    1.0,
                )
            )
            self._cmd_pub.publish(twist)
            time.sleep(LOOP_DT)
        self.stop()
        self.rotate_to(HEADING_LANE, START_ANGLE_TOLERANCE)

    def drive_to_parking_start(self, spot_x):
        start_x, start_y = parking_start_xy(spot_x)
        self._drive_to_lane_y(start_y)
        self._drive_lane_x(start_x, start_y)
        self._drive_to_lane_y(start_y)
        self.rotate_to(HEADING_LANE, START_ANGLE_TOLERANCE)

        pose = self._get_pose()
        if pose is not None:
            self._node.get_logger().info(
                f'Старт манёвра: x={pose.x:.2f}, y={pose.y:.2f}, '
                f'theta={pose.theta:.2f}'
            )

    def _follow_path(self, path, reverse_motion):
        if len(path) < 2:
            return

        points = path[1:] if reverse_motion else list(reversed(path[:-1]))
        final_x, final_y = points[-1]
        point_index = 0

        while point_index < len(points):
            pose = self._get_pose()
            if pose is None:
                time.sleep(LOOP_DT)
                continue

            target_x, target_y = points[point_index]
            dist = distance(pose.x, pose.y, target_x, target_y)
            is_final = point_index == len(points) - 1
            tolerance = FINAL_TOLERANCE if is_final else PATH_TOLERANCE

            if dist < tolerance:
                point_index += 1
                continue

            target_angle = angle_to_point(pose.x, pose.y, target_x, target_y)
            desired_theta = normalize_angle(
                target_angle + math.pi if reverse_motion else target_angle
            )
            angle_error = normalize_angle(desired_theta - pose.theta)

            twist = Twist()
            min_speed = FINAL_MIN_SPEED if is_final else PATH_MIN_SPEED
            speed = self._clamp(dist * 1.8, min_speed, PATH_SPEED)
            twist.linear.x = float(-speed if reverse_motion else speed)
            twist.angular.z = float(
                self._clamp(ANGULAR_KP * angle_error, -MAX_ANGULAR_SPEED, MAX_ANGULAR_SPEED)
            )
            self._cmd_pub.publish(twist)
            time.sleep(LOOP_DT)

        self.stop()

        pose = self._get_pose()
        if pose is not None:
            return distance(pose.x, pose.y, final_x, final_y)
        return None

    def parallel_park_in(self, spot_x, spot_y, feedback_cb=None):
        target_x = round(float(spot_x), 2)
        target_y = round(float(spot_y), 2)
        start_x, start_y = random_parking_start(target_x, target_y)
        self._park_start = (start_x, start_y)
        self._park_path = build_park_path(target_x, target_y, start_x, start_y)

        first_x, first_y = self._park_path[1]
        start_theta = normalize_angle(
            angle_to_point(start_x, start_y, first_x, first_y) + math.pi
        )

        self._node.get_logger().info(
            f'Заезд: random-старт ({start_x:.2f}, {start_y:.2f}) -> '
            f'цель ({target_x:.2f}, {target_y:.2f})'
        )

        self._teleport_to(start_x, start_y, start_theta)
        self._node.get_logger().info(
            f'Телепорт к старту парковки: x={start_x:.2f}, '
            f'y={start_y:.2f}, theta={start_theta:.2f}'
        )

        if feedback_cb:
            feedback_cb(0.2)

        self._follow_path(self._park_path, reverse_motion=True)

        if feedback_cb:
            feedback_cb(0.95)

        pose = self._get_pose()
        if pose is not None:
            err = distance(pose.x, pose.y, target_x, target_y)
            self._node.get_logger().info(
                f'На месте: x={pose.x:.3f}, y={pose.y:.3f}, err={err:.4f}'
            )

        if feedback_cb:
            feedback_cb(1.0)

    def parallel_park_out(self, spot_x, spot_y, feedback_cb=None):
        if not self._park_path:
            self._node.get_logger().warn('Нет сегментов заезда — выезд пропущен')
            if feedback_cb:
                feedback_cb(1.0)
            return

        if feedback_cb:
            feedback_cb(0.1)

        self._node.get_logger().info(
            f'Выезд: та же S-кривая обратно ({len(self._park_path)} точек)'
        )

        self._follow_path(self._park_path, reverse_motion=False)

        pose = self._get_pose()
        if pose is not None:
            sx, sy = self._park_start or parking_start_xy(float(spot_x))
            err = distance(pose.x, pose.y, sx, sy)
            self._node.get_logger().info(
                f'На старте: x={pose.x:.3f}, y={pose.y:.3f}, err={err:.4f}'
            )

        if feedback_cb:
            feedback_cb(1.0)
