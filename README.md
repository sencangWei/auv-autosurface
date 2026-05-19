# AutoSurfaceAndAnchor 🌊

> 基于 ROS2 Jazzy + Gazebo Harmonic 的水下机器人自主上浮与虚拟锚定仿真项目。
> “让AUV从水底自动上浮到水面目标点，并完成虚拟抛锚定位。”

![Demo](media/demo.gif)

## 📽️ 项目演示
- **完整任务**：AUV从水深3米处启动 → 自动上浮至水面 → 水平导航至目标点 → 抛锚保持站位。
- **物理仿真**：自定义浮力/阻力模型，模拟水下动力学。

## 🧰 技术栈
- **ROS2 Jazzy Jalisco**（Ubuntu 24.04）
- **Gazebo Harmonic**
- **Python 3**：浮力节点、控制器原型
- **行为树 / 状态机**（计划集成）：自主任务调度

## 🚀 快速开始（Quick Start）

### 环境要求
- Ubuntu 24.04
- ROS2 Jazzy（[安装指南](https://docs.ros.org/en/jazzy/Installation.html)）
- Gazebo（与Jazzy配套的版本，通常为Gazebo Harmonic或通过ros-gz安装）

### 安装依赖
```bash
sudo apt install ros-jazzy-gazebo-ros-pkgs ros-jazzy-gazebo-ros2-control
