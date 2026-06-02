from setuptools import find_packages, setup
import os
from glob import glob
package_name = 'auv_sim'
# 遍历 models 目录，保留子目录结构
model_data = []
for root, dirs, files in os.walk('models'):
    for f in files:
        full_path = os.path.join(root, f)               # 文件完整路径
        rel_dir = os.path.relpath(root, 'models')        # 相对于 models 的目录
        target_dir = os.path.join('share', package_name, 'models', rel_dir)
        model_data.append((target_dir, [full_path]))
setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'),
            ['launch/sim.launch.py']),
        (os.path.join('share', package_name, 'worlds'),
        glob('worlds/*.sdf')),
        ] + model_data,
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='awei',
    maintainer_email='1482268287@qq.com',
    description='TODO: Package description',
    license='Apache-2.0',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
             'buoyancy_node = auv_sim.buoyancy_node:main',
             'thrust_controller_node = auv_sim.thrust_controller_node:main',
             'depth_controller_node = auv_sim.depth_controller_node:main',
        ],
    },
)
