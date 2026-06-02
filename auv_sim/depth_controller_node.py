#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from gz.msgs10.double_pb2 import Double
from gz.transport13 import Node as GzNode
from nav_msgs.msg import Odometry


class DepthController(Node):
    def __init__(self):
        super().__init__('depth_controller_node')
        self.gz_node = GzNode()

        # 垂向推进器话题
        self.vert_pub = self.gz_node.advertise(
            '/auv_simplemodel/auv_simple/joint/vertical_thruster_joint/cmd_thrust', Double)

        # 订阅里程计获取深度
        self.odom_sub = self.create_subscription(
            Odometry,
            '/model/auv_simple/odometry',
            self.odom_callback,
            10)

        # PID 参数
        self.target_depth = -1.0   # 目标深度（单位：米，世界Z坐标，水面=0，水下为负）
        self.Kp = 150.0
        self.Ki = 5.0
        self.Kd = 50.0

        self.integral = 0.0   #积分项  累积误差
        self.prev_error = 0.0  #微分项 保存上一次的误差

        self.current_depth = None

        # 定时器，50Hz 控制循环
        self.timer = self.create_timer(0.02, self.control_loop)

    def odom_callback(self, msg: Odometry):
        # 直接取 Z 坐标（世界坐标，水下为负）
        self.current_depth = msg.pose.pose.position.z


    def control_loop(self):
        if self.current_depth is None:
            return

        error = self.target_depth - self.current_depth
        self.integral += error * 0.02    #误差面积累积
        derivative = (error - self.prev_error) / 0.02  #误差变化速率

        output = self.Kp * error + self.Ki * self.integral + self.Kd * derivative

        # 限幅（根据之前测试，61 能缓慢上浮，给足余量）
        output = max(-200.0, min(200.0, output))

        # 发布推力
        msg = Double()
        msg.data = output
        self.vert_pub.publish(msg)

        self.prev_error = error

        self.get_logger().info(f"Depth: {self.current_depth:.2f}, Error: {error:.2f}, Thr: {output:.1f}")

def main(args=None):
    rclpy.init(args=args)
    node = DepthController()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()