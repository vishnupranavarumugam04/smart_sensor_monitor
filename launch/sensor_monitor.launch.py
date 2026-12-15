
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():

    temperature_node = Node(
        package='smart_sensor_monitor',
        executable='temperature_sensor',
        name='temperature_sensor',
        output='screen'
    )

    vibration_node = Node(
        package='smart_sensor_monitor',
        executable='vibration_sensor',
        name='vibration_sensor',
        output='screen'
    )

    current_node = Node(
        package='smart_sensor_monitor',
        executable='current_sensor',
        name='current_sensor',
        output='screen'
    )

    monitor_node = Node(
        package='smart_sensor_monitor',
        executable='sensor_monitor',
        name='sensor_monitor',
        output='screen'
    )

    return LaunchDescription([
        temperature_node,
        vibration_node,
        current_node,
        monitor_node
    ])
