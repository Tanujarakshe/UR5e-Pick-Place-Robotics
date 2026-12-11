
from iodd_parser import parse_iodd
from gripper_protocol import GripperProtocol
from gripper_simulator import GripperSimulator


class PickPlaceController:

    def __init__(self):
        iodd = parse_iodd("iodd/TwoGrip-TG200-IODD1.1.xml")

        self.protocol = GripperProtocol(iodd)
        self.gripper = GripperSimulator(settling_delay=1.0)
        self.target_pose = None

    def set_target_pose(self, x, y, z):

        if not all(
            isinstance(v, (int, float)) and not isinstance(v, bool)
            for v in [x, y, z]
        ):
            raise ValueError("Target pose coordinates must be numeric")

        self.target_pose = {
            "frame_id": "base_link",
            "x": float(x),
            "y": float(y),
            "z": float(z)
        }

        print(f"Target pose received: {self.target_pose}")

    def execute(self, part_available=True, retry_part_available=True):

        print("\n========== PICK AND PLACE STARTED ==========")

        if self.target_pose is None:
            print("ERROR: No target pose received.")
            print("Pick-and-place operation aborted safely.")
            return False

        print(f"Target frame: {self.target_pose['frame_id']}")
        print(
            "Target position: "
            f"x={self.target_pose['x']:.2f}, "
            f"y={self.target_pose['y']:.2f}, "
            f"z={self.target_pose['z']:.2f}"
        )

        for step in ["Home", "Pre-Grasp", "Grasp"]:
            print(f"STEP: {step}")

        # Close gripper and verify the grasp.
        for attempt in range(2):

            print(f"\nSTEP: Close - Attempt {attempt + 1}")

            output = self.protocol.create_output(close=True)

            available = (
                part_available if attempt == 0
                else retry_part_available
            )

            status = self.gripper.process_command(
                output,
                part_available=available
            )

            print("STEP: Verify Grip")

            if status["Part Gripped"]:
                print("Grip verified successfully!")
                break

            print("Missed grasp. Reopening gripper.")

            open_output = self.protocol.create_output(
                open_gripper=True
            )
            self.gripper.process_command(open_output)

        else:
            print("ERROR: Both grasp attempts failed.")
            print("Pick-and-place operation aborted safely.")
            return False

        for step in ["Lift", "Place"]:
            print(f"STEP: {step}")

        print("STEP: Open")

        open_output = self.protocol.create_output(
            open_gripper=True
        )
        self.gripper.process_command(open_output)

        print("STEP: Retreat")
        print("\n========== PICK AND PLACE COMPLETED ==========")

        return True


if __name__ == "__main__":

    controller = PickPlaceController()

    # Verified pose from the TF transformation node.
    controller.set_target_pose(
        x=0.80,
        y=0.10,
        z=1.25
    )

    controller.execute()
