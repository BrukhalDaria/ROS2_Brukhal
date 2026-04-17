import sys
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from std_msgs.msg import String
from PyQt5.QtWidgets import QApplication, QWidget, QPushButton, QLabel, QVBoxLayout, QHBoxLayout
from PyQt5.QtCore import QTimer


class GuiNode(Node):
    def __init__(self):
        super().__init__('gui_node')

        self.publisher_ = self.create_publisher(Twist, '/cmd_vel', 10)

        self.subscription = self.create_subscription(
            String,
            '/motion_status',
            self.status_callback,
            10
        )

        self.latest_status = 'Status: Waiting for command'

    def status_callback(self, msg):
        self.latest_status = msg.data


class RobotControlGUI(QWidget):
    def __init__(self, ros_node):
        super().__init__()
        self.ros_node = ros_node

        self.current_linear_x = 0.0
        self.current_angular_z = 0.0

        self.init_ui()

        self.status_timer = QTimer()
        self.status_timer.timeout.connect(self.update_status_label)
        self.status_timer.start(100)

        self.cmd_timer = QTimer()
        self.cmd_timer.timeout.connect(self.publish_current_command)
        self.cmd_timer.start(200)

    def init_ui(self):
        self.setWindowTitle('Robot Control GUI')

        self.status_label = QLabel('Status: Waiting for command')

        self.btn_forward = QPushButton('Вперед')
        self.btn_backward = QPushButton('Назад')
        self.btn_left = QPushButton('Ліворуч')
        self.btn_right = QPushButton('Праворуч')
        self.btn_stop = QPushButton('Стоп')

        self.btn_forward.clicked.connect(self.move_forward)
        self.btn_backward.clicked.connect(self.move_backward)
        self.btn_left.clicked.connect(self.turn_left)
        self.btn_right.clicked.connect(self.turn_right)
        self.btn_stop.clicked.connect(self.stop_robot)

        layout = QVBoxLayout()
        layout.addWidget(self.status_label)
        layout.addWidget(self.btn_forward)

        middle_layout = QHBoxLayout()
        middle_layout.addWidget(self.btn_left)
        middle_layout.addWidget(self.btn_stop)
        middle_layout.addWidget(self.btn_right)

        layout.addLayout(middle_layout)
        layout.addWidget(self.btn_backward)

        self.setLayout(layout)

    def update_status_label(self):
        self.status_label.setText(self.ros_node.latest_status)

    def publish_current_command(self):
        msg = Twist()
        msg.linear.x = self.current_linear_x
        msg.angular.z = self.current_angular_z
        self.ros_node.publisher_.publish(msg)

    def set_command(self, linear_x, angular_z, status_text):
        self.current_linear_x = linear_x
        self.current_angular_z = angular_z
        self.ros_node.latest_status = status_text
        self.status_label.setText(status_text)

    def move_forward(self):
        self.set_command(1.0, 0.0, 'Status: Moving forward')

    def move_backward(self):
        self.set_command(-1.0, 0.0, 'Status: Moving backward')

    def turn_left(self):
        self.set_command(0.0, 1.0, 'Status: Turning left')

    def turn_right(self):
        self.set_command(0.0, -1.0, 'Status: Turning right')

    def stop_robot(self):
        self.set_command(0.0, 0.0, 'Status: Stopped')


def main(args=None):
    rclpy.init(args=args)
    ros_node = GuiNode()

    app = QApplication(sys.argv)
    gui = RobotControlGUI(ros_node)
    gui.show()

    ros_timer = QTimer()
    ros_timer.timeout.connect(lambda: rclpy.spin_once(ros_node, timeout_sec=0.01))
    ros_timer.start(50)

    app.exec_()

    gui.cmd_timer.stop()
    gui.status_timer.stop()
    ros_node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
