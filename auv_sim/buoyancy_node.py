#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Wrench, Vector3, Point
from gazebo_msgs.srv import ApplyBodyWrench, BodyRequest
from nav_msgs.msg import Odometry
from std_msgs.msg import Float64
import math

class BuoyancyPlugin(Node):
    def __init__(self):
        super().__init__('buoyancy_plugin')
        
        # 参数
        self.volume = 0.144          # m^3, 1.2*0.4*0.3
        self.water_density = 1025.0  # 海水密度 kg/m^3
        self.gravity = 9.81
        self.buoyancy_force = self.volume * self.water_density * self.gravity
        
        # 阻力系数
        self.linear_drag = 8       # 线性阻尼系数
        self.angular_drag = 5
        
        self.current_vel = Vector3()
        self.current_angular = Vector3()
        self.depth = 0.0
        self.surface_z = 0.0         
        
        # 订阅里程计获取速度
        self.odom_sub = self.create_subscription(
            Odometry, '/auv/odom', self.odom_callback, 10)
        
        # 订阅深度 (来自深度计)
        self.depth_sub = self.create_subscription(
            Float64, '/auv/depth', self.depth_callback, 10)
        
        # 创建服务客户端，用来施加力/力矩
        self.body_wrench_client = self.create_client(ApplyBodyWrench, '/gazebo/apply_body_wrench')

        # 等待服务上线，最多等 30 秒
        max_wait = 30  # 最大等待次数
        count = 0
        while not self.body_wrench_client.wait_for_service(timeout_sec=1.0):
            count += 1
            if count > max_wait:
                self.get_logger().fatal('Gazebo 服务在 30 秒后仍未上线，节点退出！')
                raise RuntimeError('无法连接 /gazebo/apply_body_wrench')
            self.get_logger().info(f'等待 Gazebo 服务... ({count}/{max_wait})')
        
        self.body_request = BodyRequest()
        self.body_request.body_name = 'auv_simple::base_link'
        self.body_request.reference_frame = 'world'
        
        # 定时器，以100Hz施加力
        self.timer = self.create_timer(0.01, self.apply_forces)

    def odom_callback(self, msg: Odometry):
        self.current_vel = msg.twist.twist.linear
        self.current_angular = msg.twist.twist.angular

    def depth_callback(self, msg: Float64):
        self.depth = msg.data

    def apply_forces(self):
        # 1. 计算浮力 (总是世界Z轴向上)
        obj_z = self.depth  # 假设深度计发布的是正数深度
        #这里假定 depth > 0 为水下深度
        if obj_z > 0.15:
            # 完全浸没 → 恒定浮力
            f_buoyancy = self.buoyancy_force
        elif obj_z < -0.15:  # 物体半高0.15，完全出水则无浮力
            f_buoyancy = 0.0
        else:
            # 部分浸没，线性过渡
            ratio = (obj_z + 0.15) / (0.3)  # 没入比例
            f_buoyancy = self.buoyancy_force * ratio
        
        # 2. 计算水阻力 (与速度方向相反)
        drag_x = -self.linear_drag * self.current_vel.x
        drag_y = -self.linear_drag * self.current_vel.y
        drag_z = -self.linear_drag * self.current_vel.z
        
        # 角速度阻力
        drag_roll  = -self.angular_drag * self.current_angular.x
        drag_pitch = -self.angular_drag * self.current_angular.y
        drag_yaw   = -self.angular_drag * self.current_angular.z
        
        # 3. 合成力和力矩
        wrench = Wrench()
        wrench.force.x = drag_x
        wrench.force.y = drag_y
        wrench.force.z = f_buoyancy + drag_z  # 浮力 + 垂向阻力
        
        wrench.torque.x = drag_roll
        wrench.torque.y = drag_pitch
        wrench.torque.z = drag_yaw
        
        # 4. 调用服务
        req = ApplyBodyWrench.Request()
        req.body_name = self.body_request.body_name
        req.reference_frame = self.body_request.reference_frame
        req.wrench = wrench
        req.duration.sec = 0  # 0表示持续作用，下次调用覆盖
        
        self.body_wrench_client.call_async(req)
        
def main(args=None):
    rclpy.init(args=args)
    node = BuoyancyPlugin()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()