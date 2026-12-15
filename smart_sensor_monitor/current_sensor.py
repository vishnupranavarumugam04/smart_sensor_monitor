import random

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32


class CurrentSensor(Node):

    def __init__(self):
        super().__init__('current_sensor')

        self.publisher = self.create_publisher(
            Float32,
            '/current',
            10
        )

        self.current = 5.0

        self.timer = self.create_timer(
            1.0,
            self.publish_current
        )

        self.get_logger().info('Current sensor started')

    def publish_current(self):
        self.current += random.uniform(-0.4, 0.4)
        self.current = max(0.5, min(30.0, self.current))

        msg = Float32()
        msg.data = float(self.current)

        self.publisher.publish(msg)

        self.get_logger().info(
            f'Current: {msg.data:.2f} A'
        )


def main(args=None):
    rclpy.init(args=args)

    node = CurrentSensor()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
