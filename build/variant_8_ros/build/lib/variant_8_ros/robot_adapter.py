import math
import random

class Lidar2D:
    def __init__(self):
        self.ranges = [1.0] * 360

    def get_scan(self):
        return [max(0.2, r + random.gauss(0, 0.05)) for r in self.ranges]

class Odometry:
    def __init__(self):
        self.x = 0.0
        self.y = 0.0
        self.theta = 0.0

    def get_pose(self):
        return self.x, self.y, self.theta

class SLAMEstimator:
    def estimate_pose(self, odom_x, odom_y, odom_theta, scan):
        noise = random.gauss(0, 0.02)
        x = odom_x + noise
        y = odom_y + noise * 0.5
        theta = odom_theta + noise * 0.1
        covariance = [[0.01, 0, 0], [0, 0.01, 0], [0, 0, 0.05]]
        return (x, y, theta), covariance

class GridMap:
    def __init__(self):
        self.width = 50
        self.height = 50
        self.resolution = 0.1
        self.data = [50] * (50 * 50)

    def update(self, scan, pose_x, pose_y, pose_theta):
        for i, dist in enumerate(scan):
            if 0.2 < dist < 5.0:
                angle = pose_theta + math.radians(i - 180)
                obs_x = int((pose_x + dist * math.cos(angle)) / self.resolution)
                obs_y = int((pose_y + dist * math.sin(angle)) / self.resolution)
                if 0 <= obs_x < self.width and 0 <= obs_y < self.height:
                    idx = obs_y * self.width + obs_x
                    self.data[idx] = 100

    def get_occupancy_grid(self):
        return self.data

class ScoutRobot:
    def __init__(self, node):
        self.node = node
        self.lidar = Lidar2D()
        self.odom = Odometry()
        self.estimator = SLAMEstimator()
        self.map = GridMap()
        self.pose = (0.0, 0.0, 0.0)
        self.status = "ScoutRobot готов (вариант 8)"

    def step(self):
        scan = self.lidar.get_scan()
        self.odom.x += 0.02 * math.cos(self.odom.theta)
        self.odom.y += 0.02 * math.sin(self.odom.theta)
        self.odom.theta += 0.01
        self.pose, _ = self.estimator.estimate_pose(*self.odom.get_pose(), scan)
        self.map.update(scan, *self.pose)
        self.status = f"Поза: x={self.pose[0]:.2f} y={self.pose[1]:.2f} θ={math.degrees(self.pose[2]):.1f}°"

    def get_status(self):
        return self.status

    def apply_command(self, cmd):
        self.node.get_logger().info(f"Команда: {cmd}")

    def run_scenario_a(self):
        scan = self.lidar.get_scan()
        pose, _ = self.estimator.estimate_pose(*self.odom.get_pose(), scan)
        return True, f"SCN-8A Поза: ({pose[0]:.2f}, {pose[1]:.2f}, {math.degrees(pose[2]):.1f}°)"

    def run_scenario_b(self):
        scan = self.lidar.get_scan()
        self.map.update(scan, *self.pose)
        return True, f"SCN-8B Карта обновлена"

    def stop(self):
        return True, "Разведчик остановлен"