
import json
import os

import rclpy
from rclpy.node import Node
import paho.mqtt.client as mqtt

from iodd_parser import parse_iodd
from gripper_protocol import GripperProtocol
from gripper_simulator import GripperSimulator


class MQTTBridgeNode(Node):

    def __init__(self):
        super().__init__("mqtt_bridge_node")

        # Load IODD configuration dynamically
        iodd = parse_iodd(
            "iodd/TwoGrip-TG200-IODD1.1.xml"
        )

        self.protocol = GripperProtocol(iodd)
        self.gripper = GripperSimulator(settling_delay=1.0)

        self.output_signals = (
            iodd["process_data"]["ProcessDataOut"]["signals"]
        )

        self.input_signals = (
            iodd["process_data"]["ProcessDataIn"]["signals"]
        )

        # MQTT configuration
        self.broker = os.getenv("MQTT_BROKER", "localhost")
        self.port = int(os.getenv("MQTT_PORT", "1883"))

        self.client = mqtt.Client(
            mqtt.CallbackAPIVersion.VERSION2,
            client_id="two_grip_bridge"
        )

        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message

        self.client.connect(self.broker, self.port, 60)
        self.client.loop_start()

        self.get_logger().info("MQTT bridge node started")

    # ----------------------------------------
    # MQTT CONNECTION
    # ----------------------------------------

    def on_connect(
        self, client, userdata, flags, reason_code, properties
    ):

        if reason_code == 0:

            self.get_logger().info("Connected to MQTT broker")

            client.subscribe("gripper/command")
            client.subscribe("gripper/parameter/set")
            client.subscribe("gripper/parameter/get")

        else:

            self.get_logger().error(
                f"MQTT connection failed: {reason_code}"
            )

    # ----------------------------------------
    # MQTT MESSAGE HANDLER
    # ----------------------------------------

    def on_message(self, client, userdata, message):

        try:

            payload = json.loads(message.payload.decode())

            if message.topic == "gripper/command":

                self.handle_command(payload)

            elif message.topic == "gripper/parameter/set":

                self.handle_parameter_set(payload)

            elif message.topic == "gripper/parameter/get":

                self.handle_parameter_get(payload)

        except Exception as error:

            self.get_logger().error(
                f"MQTT message error: {error}"
            )

            self.publish_message(
                "gripper/error",
                {"error": str(error)}
            )

    # ----------------------------------------
    # MQTT PUBLISH
    # ----------------------------------------

    def publish_message(self, topic, data):

        result = self.client.publish(
            topic,
            json.dumps(data),
            qos=1
        )

        if result.rc == mqtt.MQTT_ERR_SUCCESS:

            self.get_logger().info(
                f"MQTT message queued: {topic}"
            )

        else:

            self.get_logger().error(
                f"MQTT publish failed: {result.rc}"
            )

        return result

    # ----------------------------------------
    # PROCESS DATA ENCODING
    # ----------------------------------------

    def encode_input_byte(self, status):

        input_byte = 0

        # Use bit offsets parsed from the IODD.
        for name, signal in self.input_signals.items():

            if status.get(name, False):

                bit = signal["bit_offset"]
                input_byte |= (1 << bit)

        return input_byte

    # ----------------------------------------
    # PUBLISH PROCESS DATA
    # ----------------------------------------

    def publish_process_data(self, output_byte, status):

        # ProcessDataOut: command byte and decoded signals.
        output_status = {}

        for name, signal in self.output_signals.items():

            bit = signal["bit_offset"]

            output_status[name] = bool(
                output_byte & (1 << bit)
            )

        self.publish_message(
            "gripper/process_data/out",
            {
                "ProcessDataOut": output_byte,
                "signals": output_status
            }
        )

        # ProcessDataIn: dynamically encode simulator status.
        input_byte = self.encode_input_byte(status)

        # Decode the input byte using the IODD protocol.
        decoded_status = self.protocol.decode_input(input_byte)

        self.publish_message(
            "gripper/process_data/in",
            {
                "ProcessDataIn": input_byte,
                "signals": decoded_status,
                "cycle_counter": status["Cycle Counter"]
            }
        )

        self.get_logger().info(
            f"ProcessDataOut byte: {output_byte}"
        )

        self.get_logger().info(
            f"ProcessDataIn byte: {input_byte}"
        )

    # ----------------------------------------
    # GRIPPER COMMAND HANDLER
    # ----------------------------------------

    def handle_command(self, payload):

        action = payload.get("action")

        part_available = payload.get(
            "part_available", True
        )

        if action == "open":

            output = self.protocol.create_output(
                open_gripper=True
            )

            status = self.gripper.process_command(output)

            self.publish_process_data(output, status)

        elif action == "close":

            retry_part_available = payload.get(
                "retry_part_available",
                part_available
            )

            status = None

            # Maximum two grasp attempts.
            for attempt in range(2):

                self.get_logger().info(
                    f"Grasp attempt {attempt + 1}"
                )

                output = self.protocol.create_output(
                    close=True
                )

                self.publish_message(
                    "gripper/process_data/out",
                    {
                        "ProcessDataOut": output,
                        "signals": {
                            name: bool(
                                output & (1 << signal["bit_offset"])
                            )
                            for name, signal in self.output_signals.items()
                        }
                    }
                )

                available = (
                    part_available
                    if attempt == 0
                    else retry_part_available
                )

                status = self.gripper.process_command(
                    output,
                    part_available=available
                )

                self.publish_process_data(output, status)

                if status["Part Gripped"]:

                    self.get_logger().info(
                        "Successful grasp. Safe to continue."
                    )

                    break

                if attempt == 0:

                    self.get_logger().warning(
                        "Missed grasp. Reopening before retry."
                    )

                else:

                    self.get_logger().error(
                        "Both grasp attempts failed. "
                        "Aborting pick operation."
                    )

                # Reopen after every failed attempt.
                open_output = self.protocol.create_output(
                    open_gripper=True
                )

                status = self.gripper.process_command(
                    open_output
                )

                self.publish_process_data(
                    open_output, status
                )

        else:

            raise ValueError(
                "Action must be close or open"
            )

        self.publish_message(
            "gripper/status",
            status
        )

        self.get_logger().info(
            f"Gripper status published: {status}"
        )

    # ----------------------------------------
    # WRITE ACYCLIC PARAMETER
    # ----------------------------------------

    def handle_parameter_set(self, payload):

        name = payload.get("name")
        value = payload.get("value")

        self.protocol.validate_parameter_access(
            name, "write"
        )

        if name != "Gripping Force (%)":

            raise ValueError(
                "Unsupported writable parameter"
            )

        if isinstance(value, bool) or not isinstance(value, int):

            raise ValueError(
                "Gripping force must be an integer"
            )

        if not 0 <= value <= 100:

            raise ValueError(
                "Gripping force must be between 0 and 100"
            )

        self.gripper.gripping_force = value

        response = {
            "name": name,
            "value": value
        }

        self.publish_message(
            "gripper/parameter/response",
            response
        )

        self.get_logger().info(
            f"Gripping force updated to {value}%"
        )

    # ----------------------------------------
    # READ ACYCLIC PARAMETER
    # ----------------------------------------

    def handle_parameter_get(self, payload):

        name = payload.get("name")

        self.get_logger().info(
            f"Parameter read request received: {name}"
        )

        self.protocol.validate_parameter_access(
            name, "read"
        )

        if name == "Gripping Force (%)":

            value = self.gripper.gripping_force

        elif name == "Total Grip Cycles":

            value = self.gripper.cycle_counter

        else:

            raise ValueError(
                "Unsupported parameter"
            )

        response = {
            "name": name,
            "value": value
        }

        self.publish_message(
            "gripper/parameter/response",
            response
        )

        self.get_logger().info(
            f"Parameter response prepared: {response}"
        )

    # ----------------------------------------
    # CLEAN SHUTDOWN
    # ----------------------------------------

    def destroy_node(self):

        self.get_logger().info(
            "Stopping MQTT bridge..."
        )

        self.client.loop_stop()
        self.client.disconnect()

        super().destroy_node()


# --------------------------------------------
# MAIN FUNCTION
# --------------------------------------------

def main(args=None):

    rclpy.init(args=args)

    node = MQTTBridgeNode()

    try:

        rclpy.spin(node)

    except KeyboardInterrupt:

        pass

    finally:

        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":

    main()
