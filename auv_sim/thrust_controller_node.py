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

        # 左推进器（尾部左侧）
        self.left_pub = self.gz_node.advertise(
            '/auv_simplemodel/auv_simple/joint/left_thruster_joint/cmd_thrust', Double)
        # 右推进器（尾部右侧）
        self.right_pub = self.gz_node.advertise(
            '/auv_simplemodel/auv_simple/joint/right_thruster_joint/cmd_thrust', Double)
        # 垂向推进器（上下运动）
        self.vertical_pub = self.gz_node.advertise(
            '/auv_simplemodel/auv_simple/joint/vertical_thruster_joint/cmd_thrust', Double)

        self.cmd_sub = self.create_subscription(Twist, 'cmd_vel', self.cmd_callback, 10)

    def cmd_callback(self, msg):
        surge = msg.linear.x          # 前进速度
        yaw_rate = msg.angular.z      # 偏航角速度
        vertical = msg.linear.z       # 垂向速度

        # 推力分配参数
        gain = 100.0     # 推力系数
        arm = 0.15       # 力臂（推进器距中轴距离，米）

        # 左右推力分配（差速转向核心）
        left_thrust = gain * surge + gain * arm * yaw_rate
        right_thrust = gain * surge - gain * arm * yaw_rate

        # 限幅
        left_thrust = max(-200.0, min(200.0, left_thrust))
        right_thrust = max(-200.0, min(200.0, right_thrust))
        vert_thrust = max(-200.0, min(200.0, gain * vertical))

        # 发布
        left_msg = Double()
        left_msg.data = left_thrust
        self.left_pub.publish(left_msg)

        right_msg = Double()
        right_msg.data = right_thrust
        self.right_pub.publish(right_msg)

        vert_msg = Double()
        vert_msg.data = vert_thrust
        self.vertical_pub.publish(vert_msg)
        self.get_logger().info(f"L:{left_thrust:.1f} R:{right_thrust:.1f} V:{vert_thrust:.1f}")
def main(args=None):
    rclpy.init(args=args)
    node = ThrustController()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()