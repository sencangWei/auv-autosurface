from launch import LaunchDescription
from launch.actions import ExecuteProcess
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os


def generate_launch_description():
    pkg_share = get_package_share_directory("auv_sim")

    model_path = os.path.join(pkg_share, "models")
    world_path = os.path.join(pkg_share, "worlds", "underwater.sdf")

    # 启动 Gazebo
    gazebo = ExecuteProcess(
        cmd=[
            "bash", "-c",
            f"export DISPLAY=:0 && "
            f"export LIBGL_ALWAYS_SOFTWARE=1 && "
            f"export GZ_SIM_RESOURCE_PATH={model_path} && "
            f"gz sim -v 4 -r {world_path}"
        ],
        output="screen"
    )

    # IMU 桥接
    imu_bridge = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        name="imu_bridge",
        arguments=[
            "/world/underwater/model/auv_simple/link/base_link/sensor/imu_sensor/imu@sensor_msgs/msg/Imu@gz.msgs.IMU"
        ],
        output="screen"
    )

    # ★ 新增：里程计桥接
    odom_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        name='odom_bridge',
        arguments=[
            '/model/auv_simple/odometry@nav_msgs/msg/Odometry@gz.msgs.Odometry'
        ],
        output='screen'
    )

    # 新增：推力控制节点
    thrust_controller_node = Node(
        package="auv_sim",
        executable="thrust_controller_node",
        name="thrust_controller_node",
        output="screen"
    )

    depth_controller_node = Node(
        package='auv_sim',
        executable='depth_controller_node',
        name='depth_controller_node',
        output='screen'
)
    return LaunchDescription([
        gazebo,
        imu_bridge,
        odom_bridge,
        thrust_controller_node,
        depth_controller_node
    ])