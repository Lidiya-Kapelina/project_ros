import rclpy
from rclpy.node import Node

from parking_interfaces.msg import ParkingSpot
from parking_interfaces.srv import FindNearestSpot, ReleaseSpot
from parking_turtle.spots import ALL_PARKING_SPOTS
from parking_turtle.parking_spot_store import ParkingSpotStore


def spot_to_msg(spot):
    msg = ParkingSpot()
    msg.id = spot.id
    msg.x = spot.x
    msg.y = spot.y
    return msg


class FindNearestServer(Node):

    def __init__(self):
        super().__init__('find_nearest_server')
        self._store = ParkingSpotStore(ALL_PARKING_SPOTS)

        self.create_service(
            FindNearestSpot, 'find_nearest_spot', self._handle_find)
        self.create_service(
            ReleaseSpot, 'release_spot', self._handle_release)

        ids = [s.id for s in ALL_PARKING_SPOTS]
        self.get_logger().info(
            f'Сервер готов. Свободные места: {ids}')

    def _handle_find(self, request, response):
        nearest, dist = self._store.take_nearest(
            request.turtle_x, request.turtle_y)

        if nearest is None:
            response.success = False
            response.distance = 0.0
            return response

        response.nearest = spot_to_msg(nearest)
        response.distance = float(dist)
        response.success = True

        self.get_logger().info(
            f'Запрос ({request.turtle_x:.1f}, {request.turtle_y:.1f}) -> '
            f'следующее место id={nearest.id}, осталось: {self._store.available_ids}')
        return response

    def _handle_release(self, request, response):
        self._store.mark_released(request.spot_id)
        response.success = True
        self.get_logger().info(
            f'Место id={request.spot_id} освобождено. '
            f'Последнее посещённое: {request.spot_id}')
        return response


def main(args=None):
    rclpy.init(args=args)
    node = FindNearestServer()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
