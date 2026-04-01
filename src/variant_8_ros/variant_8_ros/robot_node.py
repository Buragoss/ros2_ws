import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from std_srvs.srv import Trigger
from sensor_msgs.msg import LaserScan
from nav_msgs.msg import Odometry, OccupancyGrid
from geometry_msgs.msg import PoseWithCovarianceStamped
import math
from .robot_adapter import ScoutRobot

class ScoutNode(Node):
    def __init__(self):
        super().__init__('scout_node')
        self.declare_parameter('rate_hz', 10.0)
        rate = self.get_parameter('rate_hz').value
        self.robot = ScoutRobot(self)

        self.pub_scan = self.create_publisher(LaserScan, '/scout_8/lidar_scan', 10)
        self.pub_odom = self.create_publisher(Odometry, '/scout_8/odom', 10)
        self.pub_pose = self.create_publisher(PoseWithCovarianceStamped, '/scout_8/pose', 10)
        self.pub_map = self.create_publisher(OccupancyGrid, '/scout_8/map', 10)
        self.sub_cmd = self.create_subscription(String, '/scout_8/cmd', self.on_cmd, 10)

        self.srv_a = self.create_service(Trigger, '/scout_8/run_pose', self.on_run_a)
        self.srv_b = self.create_service(Trigger, '/scout_8/run_map', self.on_run_b)
        self.srv_stop = self.create_service(Trigger, '/scout_8/stop', self.on_stop)

        self.timer = self.create_timer(1.0 / rate, self.on_tick)

    def on_tick(self):
        self.robot.step()

        # LaserScan
        scan_msg = LaserScan()
        scan_msg.header.stamp = self.get_clock().now().to_msg()
        scan_msg.header.frame_id = "laser"
        scan_msg.angle_min = -math.pi
        scan_msg.angle_max = math.pi
        scan_msg.angle_increment = 2 * math.pi / 360
        scan_msg.range_min = 0.2
        scan_msg.range_max = 10.0
        scan_msg.ranges = self.robot.lidar.get_scan()
        self.pub_scan.publish(scan_msg)

        # Odometry + Pose
        x, y, theta = self.robot.pose
        odom_msg = Odometry()
        odom_msg.header.stamp = self.get_clock().now().to_msg()
        odom_msg.header.frame_id = "odom"
        odom_msg.pose.pose.position.x = x
        odom_msg.pose.pose.position.y = y
        odom_msg.pose.pose.orientation.z = math.sin(theta / 2)
        odom_msg.pose.pose.orientation.w = math.cos(theta / 2)
        self.pub_odom.publish(odom_msg)

        pose_msg = PoseWithCovarianceStamped()
        pose_msg.header = odom_msg.header
        pose_msg.pose.pose = odom_msg.pose.pose
        pose_msg.pose.covariance = [0.01 if i % 4 == 0 else 0.0 for i in range(36)]
        self.pub_pose.publish(pose_msg)

        # OccupancyGrid
        map_msg = OccupancyGrid()
        map_msg.header.stamp = self.get_clock().now().to_msg()
        map_msg.header.frame_id = "map"
        map_msg.info.resolution = 0.1
        map_msg.info.width = 50
        map_msg.info.height = 50
        map_msg.info.origin.position.x = -2.5
        map_msg.info.origin.position.y = -2.5
        map_msg.data = self.robot.map.get_occupancy_grid()
        self.pub_map.publish(map_msg)

    def on_cmd(self, msg):
        self.robot.apply_command(msg.data)

    def on_run_a(self, request, response):
        ok, text = self.robot.run_scenario_a()
        response.success = ok
        response.message = text
        return response

    def on_run_b(self, request, response):
        ok, text = self.robot.run_scenario_b()
        response.success = ok
        response.message = text
        return response

    def on_stop(self, request, response):
        ok, text = self.robot.stop()
        response.success = ok
        response.message = text
        return response

def main():
    rclpy.init()
    node = ScoutNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()