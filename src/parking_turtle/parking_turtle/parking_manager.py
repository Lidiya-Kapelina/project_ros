import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from turtlesim.msg import Pose

from parking_interfaces.msg import ParkingSpot
from parking_interfaces.action import Park
from parking_interfaces.srv import FindNearestSpot, ReleaseSpot


class ParkingManager(Node):

    WAIT_SECONDS_ON_SPOT = 10.0

    def __init__(self):
        super().__init__('parking_manager')

        self._pose = None
        self._current_target = None
        self._wait_timer = None

        self.create_subscription(Pose, '/turtle1/pose', self._pose_callback, 10)
        self._target_pub = self.create_publisher(
            ParkingSpot, 'current_target_spot', 10)

        self._find_client = self.create_client(
            FindNearestSpot, 'find_nearest_spot')
        self._release_client = self.create_client(
            ReleaseSpot, 'release_spot')
        self._park_client = ActionClient(self, Park, 'park')

        self.get_logger().info('Ожидание сервисов и action...')
        self._find_client.wait_for_service()
        self._release_client.wait_for_service()
        self._park_client.wait_for_server()

        self.get_logger().info('Старт цикла парковки')
        self._timer = self.create_timer(1.0, self._cycle_step)
        self._busy = False

    def _pose_callback(self, msg):
        self._pose = msg
        self.get_logger().info(
            f'Позиция черепахи: x={msg.x:.2f} y={msg.y:.2f}',
            throttle_duration_sec=1.0)

    def _cycle_step(self):
        if self._busy or self._pose is None:
            return
        self._busy = True
        self._request_nearest_spot()

    def _request_nearest_spot(self):
        request = FindNearestSpot.Request()
        request.turtle_x = float(self._pose.x)
        request.turtle_y = float(self._pose.y)

        future = self._find_client.call_async(request)
        future.add_done_callback(self._on_nearest_spot)

    def _on_nearest_spot(self, future):
        response = future.result()

        if response is None or not response.success:
            self.get_logger().error('Сервис find_nearest_spot не ответил')
            self._busy = False
            return

        self._current_target = response.nearest
        target = self._current_target

        self.get_logger().info(
            f'Сервер выдал место id={target.id} '
            f'({target.x:.1f}, {target.y:.1f}), dist={response.distance:.2f}')
        self._target_pub.publish(target)

        self._send_park_goal(unpark=False)

    def _send_park_goal(self, unpark):
        target = self._current_target
        if target is None:
            self._busy = False
            return

        goal = Park.Goal()
        goal.x = float(target.x)
        goal.y = float(target.y)
        goal.unpark = bool(unpark)

        send_future = self._park_client.send_goal_async(goal)
        send_future.add_done_callback(
            lambda f: self._on_goal_response(f, unpark)
        )

    def _on_goal_response(self, future, unpark):
        goal_handle = future.result()

        if goal_handle is None or not goal_handle.accepted:
            self.get_logger().error('Action park отклонён')
            self._busy = False
            return

        result_future = goal_handle.get_result_async()
        result_future.add_done_callback(
            lambda f: self._on_action_result(f, unpark)
        )

    def _on_action_result(self, future, unpark):
        result = future.result().result

        if not result.success:
            self.get_logger().error(f'Action park: {result.message}')
            self._busy = False
            return

        if not unpark:
            self.get_logger().info(
                f'Стоим на месте {self.WAIT_SECONDS_ON_SPOT:.0f} сек...')
            if self._wait_timer is not None:
                self._wait_timer.cancel()
            self._wait_timer = self.create_timer(
                self.WAIT_SECONDS_ON_SPOT,
                self._on_wait_done
            )
            return

        self._release_current_spot()

    def _on_wait_done(self):
        if self._wait_timer is not None:
            self._wait_timer.cancel()
            self._wait_timer = None
        self._send_park_goal(unpark=True)

    def _release_current_spot(self):
        target = self._current_target
        if target is None:
            self._busy = False
            return

        release_req = ReleaseSpot.Request()
        release_req.spot_id = int(target.id)

        release_future = self._release_client.call_async(release_req)
        release_future.add_done_callback(self._on_released)

    def _on_released(self, future):
        _ = future.result()
        self._current_target = None
        self._busy = False


def main(args=None):
    rclpy.init(args=args)
    node = ParkingManager()
    executor = rclpy.executors.MultiThreadedExecutor()
    executor.add_node(node)
    try:
        executor.spin()
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
