
import sys

sys.path.insert(0, "ur5e_pick_place")

from gripper_simulator import GripperSimulator

gripper = GripperSimulator(settling_delay=0.5)

print("\n========== TEST 1: SUCCESSFUL GRASP ==========")

status = gripper.process_command(
    output_byte=1,
    part_available=True
)

print("Status:", status)

assert status["Gripper Fully Closed"] is True
assert status["Part Gripped"] is True
assert status["Cycle Counter"] == 1

print("PASS: Successful grasp detected")


print("\n========== TEST 2: MISSED GRASP ==========")

gripper.process_command(output_byte=2)

status = gripper.process_command(
    output_byte=1,
    part_available=False
)

print("Status:", status)

assert status["Gripper Fully Closed"] is True
assert status["Part Gripped"] is False

print("PASS: Missed grasp detected")


print("\n========== TEST 3: OPEN GRIPPER ==========")

status = gripper.process_command(output_byte=2)

print("Status:", status)

assert status["Gripper Fully Open"] is True
assert status["Part Gripped"] is False

print("PASS: Gripper reopened successfully")

print("\nALL SIMULATOR TESTS PASSED")
