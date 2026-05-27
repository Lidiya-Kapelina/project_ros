from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(package='turtlesim', executable='turtlesim_node', name='turtlesim'),
        Node(package='parking_turtle', executable='find_nearest_server'),
        Node(package='parking_turtle', executable='park_server'),
        Node(package='parking_turtle', executable='parking_manager'),
    ])
