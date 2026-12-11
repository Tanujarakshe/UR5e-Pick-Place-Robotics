
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseArray

from pick_place_controller import PickPlaceController


class ROSPickPlaceController(Node):

    def __init__(self):
        super().__init__("pick_place_controller")

        self.controller = PickPlaceController()
        self.execution_started = False

        self.subscription = self.create_subscription(
            PoseArray,
            "/vision/robot_base_poses",
            self.pose_callback,
            10
        )

        self.get_logger().info(
            "Pick-and-place controller waiting for vision poses..."
        )

    def pose_callback(self, msg):

        if self.execution_started:
            return

        if not msg.poses:
            self.get_logger().warning("No target poses received.")
            return

        pose = msg.poses[0]

        x = pose.position.x
        y = pose.position.y
        z = pose.position.z

        self.get_logger().info(
            f"Received target pose: x={x:.2f}, y={y:.2f}, z={z:.2f}"
        )

        self.controller.set_target_pose(x, y, z)

        self.execution_started = True

        success = self.controller.execute()

        if success:
            self.get_logger().info(
                "Pick-and-place simulation completed successfully."
            )
        else:
            self.get_logger().error(
                "Pick-and-place simulation failed."
            )

        self.destroy_node()
        rclpy.shutdown()


def main(args=None):

    rclpy.init(args=args)

    node = ROSPickPlaceController()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        if rclpy.ok():
            node.destroy_node()
            rclpy.shutdown()


if __name__ == "__main__":
    main()
