
import rclpy
from rclpy.node import Node

from geometry_msgs.msg import PoseArray, Pose
from std_msgs.msg import Float32MultiArray


class VisionNode(Node):

    def __init__(self):
        super().__init__("vision_node")

        self.pose_publisher = self.create_publisher(
            PoseArray,
            "/vision/candidate_poses",
            10
        )

        self.confidence_publisher = self.create_publisher(
            Float32MultiArray,
            "/vision/confidence",
            10
        )

        self.timer = self.create_timer(1.0, self.publish_candidates)

        self.get_logger().info("Vision node started")

    def publish_candidates(self):

        poses = PoseArray()
        poses.header.stamp = self.get_clock().now().to_msg()
        poses.header.frame_id = "camera_frame"

        # Simulated candidate object position in camera coordinates.
        pose = Pose()

        pose.position.x = 0.30
        pose.position.y = 0.10
        pose.position.z = 0.45

        pose.orientation.x = 0.0
        pose.orientation.y = 0.0
        pose.orientation.z = 0.0
        pose.orientation.w = 1.0

        poses.poses.append(pose)

        self.pose_publisher.publish(poses)

        confidence = Float32MultiArray()
        confidence.data = [0.95, 1.0]  # confidence, validity

        self.confidence_publisher.publish(confidence)

        self.get_logger().info(
            "Published candidate pose with confidence 0.95"
        )


def main(args=None):

    rclpy.init(args=args)

    node = VisionNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
