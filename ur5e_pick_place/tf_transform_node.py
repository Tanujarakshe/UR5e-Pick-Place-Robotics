
import rclpy
from rclpy.node import Node

from geometry_msgs.msg import PoseArray, PoseStamped, TransformStamped
from tf2_ros import Buffer, TransformListener, StaticTransformBroadcaster
from tf2_ros import TransformException

import tf2_geometry_msgs


class TFTransformNode(Node):

    def __init__(self):
        super().__init__("tf_transform_node")

        # TF2 buffer and listener
        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(
            self.tf_buffer,
            self
        )

        # Static transform broadcaster
        self.static_broadcaster = StaticTransformBroadcaster(self)

        # Publish transformed poses
        self.output_publisher = self.create_publisher(
            PoseArray,
            "/vision/robot_base_poses",
            10
        )

        # Subscribe to camera-frame poses
        self.pose_subscription = self.create_subscription(
            PoseArray,
            "/vision/candidate_poses",
            self.transform_callback,
            10
        )

        # Publish a simulated camera-to-robot transform
        self.publish_camera_transform()

        self.get_logger().info(
            "TF transformation node started"
        )

    def publish_camera_transform(self):

        transform = TransformStamped()

        transform.header.stamp = self.get_clock().now().to_msg()
        transform.header.frame_id = "base_link"
        transform.child_frame_id = "camera_frame"

        # SIMULATED camera position relative to robot base.
        # Replace these values with calibrated measurements later.
        transform.transform.translation.x = 0.50
        transform.transform.translation.y = 0.0
        transform.transform.translation.z = 0.80

        transform.transform.rotation.x = 0.0
        transform.transform.rotation.y = 0.0
        transform.transform.rotation.z = 0.0
        transform.transform.rotation.w = 1.0

        self.static_broadcaster.sendTransform(transform)

        self.get_logger().info(
            "Published base_link to camera_frame transform"
        )

    def transform_callback(self, message):

        output = PoseArray()
        output.header.stamp = self.get_clock().now().to_msg()
        output.header.frame_id = "base_link"

        for pose in message.poses:

            stamped_pose = PoseStamped()
            stamped_pose.header = message.header
            stamped_pose.pose = pose

            try:
                transformed_pose = self.tf_buffer.transform(
                    stamped_pose,
                    "base_link"
                )

                output.poses.append(transformed_pose.pose)

            except TransformException as error:
                self.get_logger().warning(
                    f"TF transformation unavailable: {error}"
                )
                return

        self.output_publisher.publish(output)

        if output.poses:
            position = output.poses[0].position

            self.get_logger().info(
                f"Robot base position: "
                f"x={position.x:.2f}, "
                f"y={position.y:.2f}, "
                f"z={position.z:.2f}"
            )


def main(args=None):

    rclpy.init(args=args)

    node = TFTransformNode()

    try:
        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
