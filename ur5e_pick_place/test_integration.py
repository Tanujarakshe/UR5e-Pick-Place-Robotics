
import sys
import unittest

sys.path.insert(0, "ur5e_pick_place")

from iodd_parser import parse_iodd
from gripper_protocol import GripperProtocol
from gripper_simulator import GripperSimulator


class TestGripperIntegration(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.iodd = parse_iodd(
            "iodd/TwoGrip-TG200-IODD1.1.xml"
        )
        cls.protocol = GripperProtocol(cls.iodd)

    def setUp(self):
        self.gripper = GripperSimulator(settling_delay=0)

    def test_close_command(self):
        output = self.protocol.create_output(close=True)
        status = self.gripper.process_command(output)

        self.assertTrue(status["Gripper Fully Closed"])
        self.assertTrue(status["Part Gripped"])

    def test_open_command(self):
        output = self.protocol.create_output(
            open_gripper=True
        )
        status = self.gripper.process_command(output)

        self.assertTrue(status["Gripper Fully Open"])
        self.assertFalse(status["Part Gripped"])

    def test_missed_grasp(self):
        output = self.protocol.create_output(close=True)
        status = self.gripper.process_command(
            output,
            part_available=False
        )

        self.assertFalse(status["Part Gripped"])
        self.assertTrue(status["Gripper Fully Closed"])

    def test_process_data_encoding(self):
        output = self.protocol.create_output(close=True)

        self.assertEqual(output, 1)

        status = self.gripper.process_command(output)
        input_byte = 0

        for name, signal in self.iodd[
            "process_data"
        ]["ProcessDataIn"]["signals"].items():

            if status.get(name, False):
                input_byte |= 1 << signal["bit_offset"]

        self.assertEqual(input_byte, 5)

    def test_simultaneous_commands_rejected(self):
        with self.assertRaises(ValueError):
            self.protocol.create_output(
                close=True,
                open_gripper=True
            )

    def test_read_only_parameter_rejected(self):
        with self.assertRaises(PermissionError):
            self.protocol.validate_parameter_access(
                "Total Grip Cycles",
                "write"
            )

    def test_writable_parameter_allowed(self):
        self.assertTrue(
            self.protocol.validate_parameter_access(
                "Gripping Force (%)",
                "write"
            )
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
