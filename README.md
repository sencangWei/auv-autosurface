# AutoSurfaceAndAnchor 🌊

> 基于 ROS2 Jazzy + Gazebo Harmonic 的水下机器人自主上浮与虚拟锚定仿真项目。
> “让AUV从水底自动上浮到水面目标点，并完成虚拟抛锚定位。”

![Demo](media/demo.gif)

## 📽️ 项目演示
- **已实现**：AUV在水下环境中的多自由度运动控制（进退、升降），通过键盘遥控实时操作。
- **物理仿真**：使用Gazebo内置Buoyancy/Hydrodynamics/Thruster系统插件，构建真实的水下动力学环境。

## 🗺️ 开发路线 (Roadmap)
- [x] 第一阶段：Jazzy仿真环境搭建 + 浮力/水动力配置
- [x] 第二阶段：双推进器建模与控制，键盘遥控多自由度运动
- [ ] 第三阶段：自主上浮PID控制
- [ ] 第四阶段：水平面GPS导航
- [ ] 第五阶段：虚拟锚释放与锚定监控
- [ ] 第六阶段：完整状态机与失败恢复

## 🧰 技术栈
- **ROS2 Jazzy Jalisco**（Ubuntu 24.04）
- **Gazebo Harmonic**
- **Python 3**：推力控制节点、键盘遥控映射
- **gz-transport**：直接与Gazebo推进器插件通信
- **行为树 / 状态机**（计划集成）：自主任务调度

## 🚀 快速开始（Quick Start）

### 环境要求
- Ubuntu 24.04
- ROS2 Jazzy（[安装指南](https://docs.ros.org/en/jazzy/Installation.html)）
- Gazebo Harmonic（与Jazzy配套）

### 安装依赖
```bash
sudo apt install ros-jazzy-gazebo-ros-pkgs ros-jazzy-teleop-twist-keyboard
