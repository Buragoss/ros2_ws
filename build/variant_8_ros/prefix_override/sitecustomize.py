import sys
if sys.prefix == '/opt/homebrew/Caskroom/miniforge/base/envs/ros_kilted':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/Users/vyacheslav/ros2_ws/install/variant_8_ros'
