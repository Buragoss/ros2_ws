import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from std_srvs.srv import Trigger

class OperatorNode(Node):
    def __init__(self):
        super().__init__('operator_node')
        self.pub_cmd = self.create_publisher(String, '/scout_8/cmd', 10)
        self.cli_a = self.create_client(Trigger, '/scout_8/run_pose')
        self.cli_b = self.create_client(Trigger, '/scout_8/run_map')
        self.cli_stop = self.create_client(Trigger, '/scout_8/stop')

        self.test_count = 0
        self.timer = self.create_timer(3.0, self.test)

    def test(self):
        self.pub_cmd.publish(String(data=f"Тестовая команда #{self.test_count}"))
        for cli, name in [(self.cli_a, "run_pose"), (self.cli_b, "run_map")]:
            if cli.wait_for_service(1.0):
                future = cli.call_async(Trigger.Request())
                rclpy.spin_until_future_complete(self, future, timeout_sec=2.0)
                if future.result():
                    self.get_logger().info(f"{name}: {future.result().message}")
                else:
                    self.get_logger().warn(f"{name}: сервис не ответил")

        self.test_count += 1
        if self.test_count >= 3:
            self.timer.cancel()
            self.get_logger().info("Тестирование завершено")

def main():
    rclpy.init()
    node = OperatorNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()