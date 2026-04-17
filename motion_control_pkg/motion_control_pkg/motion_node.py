import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist


class MotionNode(Node):

    def __init__(self):
        super().__init__('motion_node')

        self.subscription = self.create_subscription(
            Twist,
            '/cmd_vel',
            self.listener_callback,
            10
        )

        self.max_linear = 2.0
        self.max_angular = 2.0

    def listener_callback(self, msg):
        linear = msg.linear.x
        angular = msg.angular.z

        if abs(linear) > self.max_linear:
            self.get_logger().warn(
                f'Linear speed too high: {linear} -> limited to {self.max_linear}'
            )
            linear = max(min(linear, self.max_linear), -self.max_linear)

        if abs(angular) > self.max_angular:
            self.get_logger().warn(
                f'Angular speed too high: {angular} -> limited to {self.max_angular}'
            )
            angular = max(min(angular, self.max_angular), -self.max_angular)

        self.get_logger().info(
            f'Received cmd_vel -> linear.x: {linear}, angular.z: {angular}'
        )


def main(args=None):
    rclpy.init(args=args)

    node = MotionNode()

    rclpy.spin(node)

    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
