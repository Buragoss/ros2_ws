from setuptools import setup
import os
from glob import glob

package_name = 'variant_8_ros'

setup(
    name=package_name,
    version='0.0.1',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        # Launch files
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        # Config files (params + cyclonedds)
        (os.path.join('share', package_name, 'config'), 
         glob('config/*.yaml') + glob('config/*.xml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Student',
    maintainer_email='student@email.com',
    description='Вариант 8 — Робот-разведчик (SLAM)',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'robot_node = variant_8_ros.robot_node:main',
            'operator_node = variant_8_ros.operator_node:main',
        ],
    },
)