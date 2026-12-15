
import random

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32


class VibrationSensor(Node):

    def __init__(self):
        super().__init__('vibration_sensor')

        self.publisher = self.create_publisher(
            Float32,
            '/vibration',
            10
        )

        self.vibration = 2.0

        self.timer = self.create_timer(
            1.0,
            self.publish_vibration
        )

        self.get_logger().info('Vibration sensor started')

    def publish_vibration(self):
        self.vibration += random.uniform(-0.3, 0.3)
        self.vibration = max(0.5, min(15.0, self.vibration))

        msg = Float32()
        msg.data = float(self.vibration)

        self.publisher.publish(msg)

        self.get_logger().info(
            f'Vibration: {msg.data:.2f} mm/s'
        )


def main(args=None):
    rclpy.init(args=args)

    node = VibrationSensor()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
