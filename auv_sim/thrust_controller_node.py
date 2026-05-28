#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from gz.msgs10.double_pb2 import Double
from gz.transport13 import Node as GzNode

class ThrustController(Node):
    def __init__(self):
        super().__init__('thrust_controller_node')
        self.gz_node = GzNode()

        # 主推进器（前后运动）
        self.main_thrust_pub = self.gz_node.advertise(
            '/auv_simplemodel/auv_simple/joint/propeller_joint/cmd_thrust', Double)

        # 垂向推进器（上下运动）
        self.vertical_thrust_pub = self.gz_node.advertise(
            '/auv_simplemodel/auv_simple/joint/vertical_thruster_joint/cmd_thrust', Double)

        self.cmd_sub = self.create_subscription(
            Twist, 'cmd_vel', self.cmd_callback, 10)

    def cmd_callback(self, msg):
        # 主推：linear.x 映射为前后推力 限幅 ±200
        main_thrust = msg.linear.x * 100.0
        main_thrust = max(-200.0, min(200.0, main_thrust))

        main_msg = Double()
        main_msg.data = main_thrust
        self.main_thrust_pub.publish(main_msg)

        # 垂推：linear.z 映射为上下推力 限幅 ±200
        vert_thrust = msg.linear.z * 100.0
        vert_thrust = max(-200.0, min(200.0, vert_thrust))

        vert_msg = Double()
        vert_msg.data = vert_thrust
        self.vertical_thrust_pub.publish(vert_msg)
        self.get_logger().info(f"Main: {main_thrust:.1f}, Vert: {vert_thrust:.1f}")
def main(args=None):
    rclpy.init(args=args)
    node = ThrustController()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()