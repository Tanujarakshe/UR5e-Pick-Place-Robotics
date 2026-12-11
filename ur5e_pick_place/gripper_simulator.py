
import time


class GripperSimulator:

    def __init__(self, settling_delay=1.0):
        self.settling_delay = settling_delay

        self.is_open = True
        self.is_closed = False
        self.part_gripped = False

        self.cycle_counter = 0
        self.gripping_force = 50

    def process_command(self, output_byte, part_available=True):

        close_command = bool(output_byte & 1)
        open_command = bool(output_byte & 2)

        if close_command and open_command:
            raise ValueError("Close and Open cannot run together")

        if close_command:
            print("Closing gripper...")
            time.sleep(self.settling_delay)

            self.is_open = False
            self.is_closed = True

            if part_available:
                self.part_gripped = True
                self.cycle_counter += 1
                print("Part successfully gripped")
            else:
                self.part_gripped = False
                print("MISSED GRASP: No part detected")

        elif open_command:
            print("Opening gripper...")
            time.sleep(self.settling_delay)

            self.is_open = True
            self.is_closed = False
            self.part_gripped = False

            print("Gripper fully open")

        return self.get_status()

    def get_status(self):

        return {
            "Gripper Fully Open": self.is_open,
            "Gripper Fully Closed": self.is_closed,
            "Part Gripped": self.part_gripped,
            "Cycle Counter": self.cycle_counter
        }
