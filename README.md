# Smart Sensor Monitoring System

A ROS 2-based industrial motor health monitoring system that simulates temperature, vibration, and current sensors to detect abnormal operating conditions, identify sensor failures, and monitor recovery.

## 1. Project Overview

Industrial motors are commonly monitored using sensors to identify abnormal operating conditions before they lead to equipment failure.

This project demonstrates a simulated industrial motor monitoring system using **ROS 2 Jazzy and Python**.

Three independent sensor nodes publish readings. A central monitoring node subscribes to the sensor topics, evaluates motor health, detects sensor communication failures, and records events in a CSV log.

## 2. Features

- Three independent sensor publisher nodes.
- Real-time sensor data communication using ROS 2 topics.
- Temperature, vibration, and current health classification.
- Unified motor health assessment.
- Sensor timeout and failure detection.
- Sensor recovery detection.
- Runtime parameter configuration.
- Periodic motor health reporting.
- CSV-based event logging.
- Single-command system launch.
- Automated health-logic unit tests.


## 3. System Architecture

The system follows a publisher-subscriber architecture using ROS 2 topics.

Three independent sensor nodes publish simulated sensor readings to the central monitoring node.

```mermaid
flowchart TB
    T["Temperature Sensor Node"]
    V["Vibration Sensor Node"]
    C["Current Sensor Node"]

    T -->|"/temperature"| M
    V -->|"/vibration"| M
    C -->|"/current"| M

    M["Central Sensor Monitor"]

    M --> H["Motor Health Assessment"]
    M --> F["Sensor Failure & Recovery Detection"]
    M --> P["Dynamic Parameter Configuration"]

    H --> R["Periodic Health Reports"]
    F --> R
    R --> L["CSV Event Logger"]
    P --> L
```

### Node responsibilities

| Node | Responsibility |
|---|---|
| `temperature_sensor` | Publishes simulated temperature |
| `vibration_sensor` | Publishes simulated vibration |
| `current_sensor` | Publishes simulated current |
| `sensor_monitor` | Subscribes to all three topics and evaluates motor health |

The central monitoring node also handles sensor timeouts, recovery detection, runtime parameters, and CSV event logging.


## 4. Technology Stack

| Component | Technology |
|---|---|
| Operating System | Ubuntu |
| Middleware | ROS 2 Jazzy |
| Programming Language | Python 3 |
| Communication | ROS 2 Topics |
| Message Type | std_msgs/Float32 |
| Testing | pytest |
| Data Logging | CSV |

## 5. Sensor Topics

| Sensor | ROS 2 Topic | Unit |
|---|---|---|
| Temperature | `/temperature` | °C |
| Vibration | `/vibration` | mm/s |
| Current | `/current` | A |

Each sensor publishes its readings independently at approximately 1 Hz.

## 6. Health Classification

The monitoring node evaluates each sensor using configurable warning and critical thresholds.

| Sensor | Warning | Critical |
|---|---:|---:|
| Temperature | 70 °C | 85 °C |
| Vibration | 4 mm/s | 7 mm/s |
| Current | 8 A | 12 A |

### Overall Motor Health

- **NORMAL:** All sensors report normal conditions.
- **WARNING:** At least one sensor reports a warning.
- **CRITICAL:** At least one sensor reports a critical condition.
- **UNKNOWN:** Sensor data is unavailable or a sensor failure is detected.

Critical conditions take priority over warnings. Missing sensor data results in an UNKNOWN motor status rather than an assumption that the motor is healthy.

## 7. Sensor Failure and Recovery

The monitoring node tracks the time of the latest reading from each sensor.

If a sensor does not publish within the configured timeout period:

1. The sensor is marked as failed.
2. A sensor failure event is recorded.
3. The overall motor status becomes UNKNOWN.
4. A recovery event is recorded when valid sensor data resumes.

This demonstrates basic fault-monitoring and fail-safe reporting behaviour.

## 8. Project Structure

```text
smart_sensor_monitor/
│
├── launch/
│   └── sensor_monitor.launch.py
│
├── resource/
│   └── smart_sensor_monitor
│
├── smart_sensor_monitor/
│   ├── __init__.py
│   ├── temperature_sensor.py
│   ├── vibration_sensor.py
│   ├── current_sensor.py
│   ├── sensor_monitor.py
│   └── health_logic.py
│
├── test/
│   ├── test_health_logic.py
│   ├── test_copyright.py
│   ├── test_flake8.py
│   └── test_pep257.py
│
├── package.xml
├── setup.py
├── setup.cfg
├── .gitignore
└── README.md
```

## 9. Installation and Execution

### Prerequisites

- Ubuntu 24.04
- ROS 2 Jazzy
- Python 3
- colcon

### Create a ROS 2 workspace

```bash
mkdir -p ~/ros2_challenge_ws/src
cd ~/ros2_challenge_ws/src
```

Clone this repository into the `src` directory:

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
```

### Build the package

```bash
cd ~/ros2_challenge_ws

source /opt/ros/jazzy/setup.bash

colcon build --symlink-install

source install/setup.bash
```

### Launch the complete system

```bash
ros2 launch smart_sensor_monitor sensor_monitor.launch.py
```

This starts all three sensor publishers and the central monitoring node.

## 10. Monitoring Sensor Topics

Open another terminal and source the workspace:

```bash
source /opt/ros/jazzy/setup.bash
source ~/ros2_challenge_ws/install/setup.bash
```

Check available topics:

```bash
ros2 topic list
```

Monitor individual sensor readings:

```bash
ros2 topic echo /temperature
ros2 topic echo /vibration
ros2 topic echo /current
```

Check publishing frequency:

```bash
ros2 topic hz /temperature
```

## 11. Runtime Parameter Configuration

The monitoring node supports runtime parameter updates without restarting the node.

Example:

```bash
ros2 param set /sensor_monitor temperature_warning 75.0
```

Update the sensor timeout:

```bash
ros2 param set /sensor_monitor sensor_timeout 5.0
```

Check the updated parameter:

```bash
ros2 param get /sensor_monitor sensor_timeout
```

Available parameters:

- `temperature_warning`
- `temperature_critical`
- `vibration_warning`
- `vibration_critical`
- `current_warning`
- `current_critical`
- `sensor_timeout`

## 12. Automated Testing

Run the package tests:

```bash
cd ~/ros2_challenge_ws/src/smart_sensor_monitor

python3 -m pytest test/ -v
```

The health-logic tests cover:

- Normal motor condition.
- Warning condition.
- Critical condition.
- Critical priority over warning.
- Unknown sensor status.
- Empty sensor input.
- Invalid sensor status.

**Latest recorded test result:** 11 passed, 1 skipped.

## 13. CSV Event Logging

The monitoring system records timestamped motor health reports and events.

Supported event types include:

- `MOTOR_HEALTH_REPORT`
- `SENSOR_FAILURE`
- `SENSOR_RECOVERY`
- `MOTOR_STATUS_UNKNOWN`
- `PARAMETER_UPDATE`

The CSV log provides a record of sensor readings, health classifications, and monitoring events.

## 14. Current Project Status

Implemented and tested:

- ROS 2 sensor publisher nodes.
- Multi-sensor subscription and integration.
- Motor health classification.
- Sensor failure and recovery detection.
- Dynamic parameter updates.
- Periodic health reporting.
- CSV event logging.
- ROS 2 launch integration.
- Automated unit tests.

## 15. Future Improvements

- Real industrial sensors and microcontroller integration.
- Live monitoring dashboard.
- Historical sensor-data visualization.
- Predictive maintenance using machine learning.
- Integration with a simulated or physical robotic platform.
- Industrial communication protocols.

## 16. Project Objective

The objective is to demonstrate how ROS 2 can be used to build modular industrial monitoring systems with sensor communication, health assessment, fault detection, and event logging.

**Project:** Smart Sensor Monitoring System  
**Framework:** ROS 2 Jazzy  
**Language:** Python  
**Domain:** Robotics and Industrial Automation
