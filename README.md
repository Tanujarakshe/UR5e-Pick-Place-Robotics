# UR5e Pick-and-Place Robotics Application

## Project Overview

A containerized ROS 2 Python application demonstrating a simulated autonomous pick-and-place workflow for a UR5e robotic arm with a TwoGrip TG-200 gripper.

The application integrates simulated vision, TF2 coordinate transformations, MQTT communication, dynamic IODD XML parsing, gripper protocol handling, and pick-and-place control.

**Important:** This project is a software simulation. It does not directly control a physical UR5e robot.

## Technologies Used

- Python
- ROS 2 Lyrical
- Docker and Docker Compose
- Eclipse Mosquitto and MQTT
- TF2
- XML and IODD parsing
- Unit testing

## Key Features

- Simulated vision-based object detection.
- Object pose publishing with confidence information.
- Camera-to-robot coordinate transformation using TF2.
- ROS 2-based pick-and-place controller.
- Dynamic TwoGrip TG-200 IODD XML parsing.
- MQTT-based gripper command and status communication.
- Gripping force parameter read/write support.
- Read-only parameter protection.
- Invalid command rejection.
- Grasp detection and automatic retry.
- Safe operation abort after repeated grasp failure.
- Retained MQTT gripper status.
- Docker Compose-based application deployment.

## System Architecture

1. **Vision Node:** Generates simulated object detection poses.
2. **TF Transform Node:** Transforms object coordinates from `camera_frame` to `base_link`.
3. **ROS 2 Controller:** Receives transformed poses and initiates the simulated pick-and-place sequence.
4. **Gripper Protocol:** Converts gripper commands into process-data bytes.
5. **Gripper Simulator:** Simulates opening, closing, grasp detection, and release.
6. **MQTT Bridge:** Exchanges commands, parameters, process data, and status messages through Eclipse Mosquitto.

## Gripper Parameters

| Parameter | Index | Access | Default |
|---|---:|---|---:|
| Gripping Force (%) | 64 | Read/Write | 50 |
| Total Grip Cycles | 65 | Read Only | 0 |

## Pick-and-Place Workflow

1. Home
2. Pre-Grasp
3. Grasp
4. Close Gripper
5. Verify Grip
6. Lift
7. Place
8. Open Gripper
9. Retreat

The controller supports one automatic grasp retry and safely aborts if both attempts fail.

## Project Structure

```text
ur5e_pick_place/
├── config/
│   └── mosquitto/
│       └── mosquitto.conf
├── iodd/
│   └── TwoGrip-TG200-IODD1.1.xml
├── ur5e_pick_place/
│   ├── iodd_parser.py
│   ├── gripper_protocol.py
│   ├── gripper_simulator.py
│   ├── mqtt_bridge.py
│   ├── vision_node.py
│   ├── tf_transform_node.py
│   ├── pick_place_controller.py
│   ├── ros_controller_node.py
│   ├── test_gripper_safety.py
│   ├── test_gripper_simulator.py
│   └── test_integration.py
├── tests/
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## Installation and Execution

### 1. Build the Docker image

```bash
docker build -t ur5e-pick-place:latest .
```

### 2. Start the application

```bash
docker compose up -d
```

### 3. Check running services

```bash
docker compose ps
```

### 4. View application logs

```bash
docker compose logs -f
```

### 5. Stop the application

```bash
docker compose down
```

The controller processes the first available vision pose and exits after completing its simulated operation.

## MQTT Topics

| Topic | Purpose |
|---|---|
| `gripper/command` | Gripper open/close commands |
| `gripper/process_data/out` | Gripper output process data |
| `gripper/process_data/in` | Gripper input process data |
| `gripper/parameter/set` | Set gripper parameters |
| `gripper/parameter/get` | Read gripper parameters |
| `gripper/parameter/response` | Parameter responses |
| `gripper/status` | Gripper status |
| `gripper/error` | Error reporting |

## Validation Performed

The following software and simulation scenarios were manually verified:

- MQTT command communication.
- Gripper opening and closing.
- Successful simulated grasp.
- Gripper release after grasp.
- Retained MQTT status updates.
- Vision pose reception.
- TF2 coordinate transformation.
- Complete simulated pick-and-place execution.
- Automatic retry after missed grasp.
- Safe abort after two failed grasp attempts.
- Safe abort when no target pose is available.

Automated unit and integration test scripts are also included in the project.

## Limitations

- Vision and gripper behaviour are simulated.
- The camera-to-robot transformation is a demonstration transform, not a physically calibrated transform.
- Home, Pre-Grasp, Lift, Place, and Retreat are simulated workflow stages.
- No physical UR5e motion commands are implemented.
- Hardware integration and safety validation remain future work.

## Future Improvements

- Integrate a physical UR5e robot using a validated ROS 2 driver.
- Implement real motion planning and trajectory execution.
- Integrate a calibrated camera and real object detection.
- Connect the physical TwoGrip TG-200 gripper.
- Add hardware safety checks and emergency-stop integration.

## Author

Developed as a Robotics Application Developer assessment project.
