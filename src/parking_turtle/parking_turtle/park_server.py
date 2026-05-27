import rclpy
from rclpy.action import ActionServer
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.node import Node
from turtlesim.msg import Pose

from geometry_msgs.msg import Twist
from parking_interfaces.action import Park
from parking_turtle.turtle_motion import TurtleMotion


class ParkServer(Node):

    def __init__(self):
        super().__init__('park_server')
        self._pose = None
        self._pose_sub = self.create_subscription(
            Pose, '/turtle1/pose', self._pose_callback, 10)
        self._cmd_pub = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self._motion = TurtleMotion(self, self._cmd_pub, self._get_pose)

        group = ReentrantCallbackGroup()
        self._action_server = ActionServer(
            self,
            Park,
            'park',
            self.execute_callback,
            callback_group=group)

        self.get_logger().info('Action park готов')

    def _pose_callback(self, msg):
        self._pose = msg

    def _get_pose(self):
        return self._pose

    def execute_callback(self, goal_handle):
        goal = goal_handle.request
        motion = self._motion

        def send_progress(value):
            feedback = Park.Feedback()
            feedback.progress = float(value)
            goal_handle.publish_feedback(feedback)

        result = Park.Result()

        if self._pose is None:
            result.success = False
            result.message = 'Нет данных /turtle1/pose'
            goal_handle.abort()
            return result

        try:
            if goal.unpark:
                self.get_logger().info(f'Выезд с ({goal.x:.1f}, {goal.y:.1f})')
                motion.parallel_park_out(goal.x, goal.y, send_progress)
                result.message = 'Выезд выполнен'
            else:
                self.get_logger().info(f'Парковка на ({goal.x:.1f}, {goal.y:.1f})')
                motion.parallel_park_in(goal.x, goal.y, send_progress)
                pose = self._pose
                if pose is not None:
                    self.get_logger().info(
                        f'Черепаха припаркована: x={pose.x:.2f}, y={pose.y:.2f}')
                result.message = 'Парковка выполнена'

            result.success = True
            goal_handle.succeed()
        except Exception as error:
            result.success = False
            result.message = str(error)
            goal_handle.abort()

        motion.stop()
        return result


def main(args=None):
    rclpy.init(args=args)
    node = ParkServer()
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
