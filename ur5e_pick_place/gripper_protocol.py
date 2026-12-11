
class GripperProtocol:

    def __init__(self, iodd_data):
        self.iodd_data = iodd_data

        self.output_signals = iodd_data["process_data"]["ProcessDataOut"]["signals"]
        self.input_signals = iodd_data["process_data"]["ProcessDataIn"]["signals"]
        self.parameters = iodd_data["parameters"]

    def create_output(self, close=False, open_gripper=False):

        if close and open_gripper:
            raise ValueError(
                "Close and Open commands cannot be active together"
            )

        output = 0

        if close:
            bit = self.output_signals["Command: Close Gripper"]["bit_offset"]
            output |= (1 << bit)

        if open_gripper:
            bit = self.output_signals["Command: Open Gripper"]["bit_offset"]
            output |= (1 << bit)

        return output

    def decode_input(self, input_byte):

        status = {}

        for name, signal in self.input_signals.items():
            bit = signal["bit_offset"]
            status[name] = bool(input_byte & (1 << bit))

        return status

    def validate_parameter_access(self, parameter_name, operation):

        if parameter_name not in self.parameters:
            raise ValueError(f"Unknown parameter: {parameter_name}")

        if operation not in ("read", "write"):
            raise ValueError("Operation must be 'read' or 'write'")

        access = self.parameters[parameter_name]["access"]

        if operation == "write" and access != "rw":
            raise PermissionError(
                f"{parameter_name} is read-only and cannot be written"
            )

        return True
