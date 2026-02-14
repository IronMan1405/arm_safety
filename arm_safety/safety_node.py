import rclpy
from rclpy.node import Node

from std_msgs.msg import Bool
from trajectory_msgs.msg import JointTrajectory

class ArmSafetyNode(Node):
    def __init__(self):
        super().__init__('arm_safety_node')

        self.create_subscription(Bool, '/arm/emergency_stop_request', self.stop_request_callback, 10)

        self.stop_pub = self.create_publisher(Bool, '/arm/emergency_stop', 10)

        self.traj_sub = self.create_subscription(JointTrajectory, '/arm/joint_trajectory', self.trajectory_callback, 10)

        self.traj_pub = self.create_publisher(JointTrajectory, '/arm/joint_trajctory', 10)

        self.emergency_active = False

        self.get_logger().info('Arm safety Ready')

    def stop_request_callback(self, msg: Bool):
        if msg.data:
            self.get_logger().error("EMERGENCY STOP ACTIVTED")
            self.emergency_active = True
        else:
            self.get_logger().info("Emergency cleared")
            self.emergency_active = False

        self.stop_pub.publish(msg)

    def trajectory_callback(self, msg: JointTrajectory):
        if self.emergency_active:
            self.get_logger().warn("Blocking trajectory due to emergency")
            return
        self.traj_pub.publish(msg)


def main():
    rclpy.init()
    node = ArmSafetyNode()
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == "__main__":
    main()
