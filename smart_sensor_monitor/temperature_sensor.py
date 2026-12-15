import random

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32


class TemperatureSensor(Node):

    def __init__(self):
        super().__init__('temperature_sensor')

        self.publisher = self.create_publisher(
            Float32,
            '/temperature',
            10
        )

        self.timer = self.create_timer(
            1.0,
            self.publish_temperature
        )

        self.temperature = 25.0

        self.get_logger().info(
            'Temperature sensor started'
        )

    def publish_temperature(self):

        self.temperature += random.uniform(-0.5, 1.5)
        self.temperature = max(20.0, min(100.0, self.temperature))
        msg = Float32()
        msg.data = self.temperature

        self.publisher.publish(msg)

        self.get_logger().info(
            f'Temperature: {msg.data:.2f} °C'
        )


def main(args=None):

    rclpy.init(args=args)

    node = TemperatureSensor()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass

    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
