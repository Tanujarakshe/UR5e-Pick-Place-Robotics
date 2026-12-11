# UR5e Pick and Place Robotics Application



## Project Overview

A containerized ROS 2 Python application that simulates an autonomous pick-and-place workflow for a UR5e robot with a TwoGrip TG-200 gripper.



The project demonstrates simulated vision-based object detection, coordinate transformation using TF2, MQTT communication, dynamic IODD parsing, gripper control, parameter handling, and grasp-failure recovery.



\*\*Note:\*\* This project is a software simulation. It does not directly control a physical UR5e robot.



## Technologies Used

\- Python

\- ROS 2 Lyrical

\- Docker and Docker Compose

\- MQTT and Eclipse Mosquitto

\- TF2

\- XML / IODD parsing

\- Unit testing



## Project Features

\- Simulated vision node publishes candidate object poses and confidence information.

\- TF2 transforms object coordinates from `camera\_frame` to `base\_link`.

\- ROS 2 controller receives transformed poses and executes a simulated pick-and-place sequence.

\- Dynamic parsing of the TwoGrip TG-200 IODD XML file.

\- MQTT-based gripper commands and process-data communication.

\- Gripping force parameter read/write support.

\- Read-only parameter write protection.

\- Rejection of simultaneous Close and Open commands.

\- Missed-grasp detection, one retry, and safe abort after repeated failure.

\- Docker Compose-based multi-container execution.



## Gripper Parameters



| Parameter | Index | Access | Default |

|---|---:|---|---:|

| Gripping Force (%) | 64 | Read/Write | 50 |

| Total Grip Cycles | 65 | Read Only | 0 |



## Pick-and-Place Sequence

1\. Home

2\. Pre-Grasp

3\. Grasp

4\. Close Gripper

5\. Verify Grip

6\. Lift

7\. Place

8\. Open Gripper

9\. Retreat



## Project Structure

```text

ur5e\_pick\_place/

â”œâ”€â”€ config/

â”‚   â””â”€â”€ mosquitto/

â”‚       â””â”€â”€ mosquitto.conf

â”œâ”€â”€ iodd/

â”‚   â””â”€â”€ TwoGrip-TG200-IODD1.1.xml

â”œâ”€â”€ ur5e\_pick\_place/

â”‚   â”œâ”€â”€ iodd\_parser.py

â”‚   â”œâ”€â”€ gripper\_protocol.py

â”‚   â”œâ”€â”€ gripper\_simulator.py

â”‚   â”œâ”€â”€ mqtt\_bridge.py

â”‚   â”œâ”€â”€ vision\_node.py

â”‚   â”œâ”€â”€ tf\_transform\_node.py

â”‚   â”œâ”€â”€ pick\_place\_controller.py

â”‚   â”œâ”€â”€ ros\_controller\_node.py

â”‚   â”œâ”€â”€ test\_gripper\_safety.py

â”‚   â”œâ”€â”€ test\_gripper\_simulator.py

â”‚   â””â”€â”€ test\_integration.py

â”œâ”€â”€ Dockerfile

â”œâ”€â”€ docker-compose.yml

â””â”€â”€ README.md

```



## Run the Application



Build the Docker image:



```bash

docker build -t ur5e-pick-place:latest .

```



Start all services:



```bash

docker compose up -d

```



Check service status:



```bash

docker compose ps

```



View logs:



```bash

docker compose logs -f

```



Stop all services:



```bash

docker compose down

```



## Run Automated Tests



```bash

docker compose run --rm --no-deps ros2 python3 -m unittest ur5e\_pick\_place/test\_integration.py -v

```



The integration test suite verifies seven gripper and protocol behaviours.



## MQTT Topics



| Topic | Purpose |

|---|---|

| `gripper/command` | Gripper commands |

| `gripper/process\_data/out` | Gripper output process data |

| `gripper/process\_data/in` | Gripper input process data |

| `gripper/parameter/set` | Set parameter |

| `gripper/parameter/get` | Read parameter |

| `gripper/parameter/response` | Parameter response |

| `gripper/status` | Gripper status |

| `gripper/error` | Error reporting |



## Limitations

\- Vision and gripper behaviour are simulated.

\- The camera-to-robot transform is a demonstration transform, not a physical calibration.

\- Robot motion steps are simulated and do not send commands to a real robot.



## Author

Developed as a Robotics Application Developer assessment project.


