
import sys

sys.path.insert(0, "ur5e_pick_place")

from iodd_parser import parse_iodd
from gripper_protocol import GripperProtocol

iodd = parse_iodd("iodd/TwoGrip-TG200-IODD1.1.xml")
gripper = GripperProtocol(iodd)

# Test 1: Reject simultaneous Close and Open
try:
    gripper.create_output(close=True, open_gripper=True)
    print("FAIL: Simultaneous command was accepted")
except ValueError as error:
    print("PASS: Simultaneous command rejected")
    print(error)

# Test 2: Reject writing to Read-Only CycleCounter
try:
    gripper.validate_parameter_access("Total Grip Cycles", "write")
    print("FAIL: Read-only write was accepted")
except PermissionError as error:
    print("PASS: Read-only write rejected")
    print(error)
