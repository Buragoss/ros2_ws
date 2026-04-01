from launch import LaunchDescription
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
    pkg = 'variant_8_ros'
    config_dir = os.path.join(get_package_share_directory(pkg), 'config')
    
    cyclonedds_config = os.path.join(config_dir, 'cyclonedds.xml')
    params = os.path.join(config_dir, 'params.yaml')

    return LaunchDescription([
        Node(
            package=pkg,
            executable='robot_node',
            name='scout_node',
            output='screen',
            parameters=[params],
            additional_env={
                'CYCLONEDDS_URI': f'file://{cyclonedds_config}',
                'ROS_LOCALHOST_ONLY': '1'
            }
        ),
        Node(
            package=pkg,
            executable='operator_node',
            name='operator_node',
            output='screen',
            additional_env={
                'CYCLONEDDS_URI': f'file://{cyclonedds_config}',
                'ROS_LOCALHOST_ONLY': '1'
            }
        ),
    ])