import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32
import random


class SensorNode(Node):
    def __init__(self):
        super().__init__('sensor_node')
        self.publisher_ = self.create_publisher(Float32, '/sensor_data', 10)
        self.timer = self.create_timer(0.1, self.timer_callback)

        self.values = []  # список для зберігання значень

    def timer_callback(self):
        value = random.uniform(0.0, 100.0)

        self.values.append(value)

        if len(self.values) > 10:
            self.values.pop(0)

        avg = sum(self.values) / len(self.values)

        msg = Float32()
        msg.data = avg

        if avg > 80.0:
            self.get_logger().warn(f'WARNING! High value: {avg:.2f}')

        if avg > 95.0:
            self.get_logger().error(f'ERROR! Critical value: {avg:.2f}')

        self.publisher_.publish(msg)
        self.get_logger().info(f'Avg sensor data: {msg.data:.2f}')


def main(args=None):
    rclpy.init(args=args)
    node = SensorNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
