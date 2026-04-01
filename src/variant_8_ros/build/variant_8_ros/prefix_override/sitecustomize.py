import sys
if sys.prefix == '/Users/vyacheslav/ros2_ws/venv':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/Users/vyacheslav/ros2_ws/src/variant_8_ros/install/variant_8_ros'
