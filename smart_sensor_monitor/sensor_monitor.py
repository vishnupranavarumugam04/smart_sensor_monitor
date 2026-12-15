import csv
from datetime import datetime
import math
import os
import time

from rcl_interfaces.msg import SetParametersResult
import rclpy
from rclpy.node import Node
from rclpy.parameter import Parameter
from smart_sensor_monitor.health_logic import determine_motor_status
from std_msgs.msg import Float32


class SensorMonitor(Node):

    def __init__(self):
        super().__init__('sensor_monitor')

        # CSV logging configuration
        self.csv_file = os.path.join(
            os.path.expanduser('~'),
            'ros2_challenge_ws',
            'motor_health_log.csv'
        )

        os.makedirs(os.path.dirname(self.csv_file), exist_ok=True)

        self.initialize_csv_log()

        # =============================================
        # 1. DECLARE PARAMETERS
        # =============================================

        self.declare_parameter('temperature_warning', 70.0)
        self.declare_parameter('temperature_critical', 85.0)

        self.declare_parameter('vibration_warning', 4.0)
        self.declare_parameter('vibration_critical', 7.0)

        self.declare_parameter('current_warning', 8.0)
        self.declare_parameter('current_critical', 12.0)

        self.declare_parameter('sensor_timeout', 2.0)

        self.load_parameters()

        self.add_on_set_parameters_callback(
            self.parameter_callback
        )

        # =============================================
        # 2. INITIALIZE SENSOR DATA
        # =============================================

        self.temperature = None
        self.vibration = None
        self.current = None

        # Store the latest message reception times
        self.last_temperature_time = None
        self.last_vibration_time = None
        self.last_current_time = None

        # Individual sensor statuses
        self.temperature_status = 'UNKNOWN'
        self.vibration_status = 'UNKNOWN'
        self.current_status = 'UNKNOWN'

        # Track failed sensors
        self.failed_sensors = set()

        # Track overall motor status
        self.last_logged_motor_status = None

        # =============================================
        # 3. CREATE SUBSCRIBERS
        # =============================================

        self.create_subscription(
            Float32,
            '/temperature',
            self.temperature_callback,
            10
        )

        self.create_subscription(
            Float32,
            '/vibration',
            self.vibration_callback,
            10
        )

        self.create_subscription(
            Float32,
            '/current',
            self.current_callback,
            10
        )

        # =============================================
        # 4. CREATE TIMERS
        # =============================================

        # Check sensor availability every 0.5 seconds
        self.create_timer(
            0.5,
            self.check_sensor_timeout
        )

        # Generate consolidated motor report every 1 second
        self.create_timer(
            1.0,
            self.publish_motor_report
        )

        self.get_logger().info(
            'Smart Sensor Monitor Started Successfully'
        )

    # =============================================
    # 5. LOAD PARAMETERS
    # =============================================

    def load_parameters(self):

        self.temperature_warning = float(
            self.get_parameter('temperature_warning').value
        )

        self.temperature_critical = float(
            self.get_parameter('temperature_critical').value
        )

        self.vibration_warning = float(
            self.get_parameter('vibration_warning').value
        )

        self.vibration_critical = float(
            self.get_parameter('vibration_critical').value
        )

        self.current_warning = float(
            self.get_parameter('current_warning').value
        )

        self.current_critical = float(
            self.get_parameter('current_critical').value
        )

        self.sensor_timeout = float(
            self.get_parameter('sensor_timeout').value
        )

    # =============================================
    # 6. DYNAMIC PARAMETER CALLBACK
    # =============================================

    def parameter_callback(self, parameters):

        candidate = {
            'temperature_warning': self.temperature_warning,
            'temperature_critical': self.temperature_critical,
            'vibration_warning': self.vibration_warning,
            'vibration_critical': self.vibration_critical,
            'current_warning': self.current_warning,
            'current_critical': self.current_critical,
            'sensor_timeout': self.sensor_timeout
        }

        for parameter in parameters:

            if parameter.name not in candidate:
                continue

            if parameter.type_ not in (
                Parameter.Type.INTEGER,
                Parameter.Type.DOUBLE
            ):
                return SetParametersResult(
                    successful=False,
                    reason='Safety parameters must be numeric.'
                )

            value = float(parameter.value)

            if not math.isfinite(value):
                return SetParametersResult(
                    successful=False,
                    reason='Parameter values must be finite.'
                )

            candidate[parameter.name] = value

        # Validate threshold pairs
        threshold_pairs = [
            ('temperature_warning', 'temperature_critical'),
            ('vibration_warning', 'vibration_critical'),
            ('current_warning', 'current_critical')
        ]

        for warning, critical in threshold_pairs:

            if candidate[warning] < 0:
                return SetParametersResult(
                    successful=False,
                    reason=f'{warning} cannot be negative.'
                )

            if candidate[critical] <= candidate[warning]:
                return SetParametersResult(
                    successful=False,
                    reason=f'{critical} must be greater than {warning}.'
                )

        if candidate['sensor_timeout'] <= 0:
            return SetParametersResult(
                successful=False,
                reason='sensor_timeout must be greater than zero.'
            )

        # Apply validated parameters
        self.temperature_warning = candidate['temperature_warning']
        self.temperature_critical = candidate['temperature_critical']

        self.vibration_warning = candidate['vibration_warning']
        self.vibration_critical = candidate['vibration_critical']

        self.current_warning = candidate['current_warning']
        self.current_critical = candidate['current_critical']

        self.sensor_timeout = candidate['sensor_timeout']

        self.write_log_entry(
            event='PARAMETER_UPDATE',
            details='Safety monitoring parameters updated'
        )

        self.get_logger().info(
            'Safety parameters updated successfully.'
        )

        return SetParametersResult(successful=True)

    # =============================================
    # 7. TEMPERATURE CALLBACK
    # =============================================

    def temperature_callback(self, msg):

        self.temperature = float(msg.data)
        self.last_temperature_time = time.monotonic()

        if self.temperature >= self.temperature_critical:
            self.temperature_status = 'CRITICAL'

        elif self.temperature >= self.temperature_warning:
            self.temperature_status = 'WARNING'

        else:
            self.temperature_status = 'NORMAL'

    # =============================================
    # 8. VIBRATION CALLBACK
    # =============================================

    def vibration_callback(self, msg):

        self.vibration = float(msg.data)
        self.last_vibration_time = time.monotonic()

        if self.vibration >= self.vibration_critical:
            self.vibration_status = 'CRITICAL'

        elif self.vibration >= self.vibration_warning:
            self.vibration_status = 'WARNING'

        else:
            self.vibration_status = 'NORMAL'

    # =============================================
    # 9. CURRENT CALLBACK
    # =============================================

    def current_callback(self, msg):

        self.current = float(msg.data)
        self.last_current_time = time.monotonic()

        if self.current >= self.current_critical:
            self.current_status = 'CRITICAL'

        elif self.current >= self.current_warning:
            self.current_status = 'WARNING'

        else:
            self.current_status = 'NORMAL'

    # =============================================
    # 10. SENSOR FAILURE DETECTION
    # =============================================

    def check_sensor_timeout(self):

        now = time.monotonic()

        sensor_times = {
            'Temperature': self.last_temperature_time,
            'Vibration': self.last_vibration_time,
            'Current': self.last_current_time
        }

        current_failures = set()

        for sensor, last_time in sensor_times.items():

            if last_time is None:
                current_failures.add(sensor)

            elif now - last_time > self.sensor_timeout:
                current_failures.add(sensor)

        # Identify new failures
        newly_failed = current_failures - self.failed_sensors

        # Identify recovered sensors
        recovered = self.failed_sensors - current_failures

        if newly_failed:

            self.get_logger().error(
                'SENSOR FAILURE DETECTED: '
                + ', '.join(sorted(newly_failed))
            )

            self.write_log_entry(
                event='SENSOR_FAILURE',
                overall_status='UNKNOWN',
                details=', '.join(sorted(newly_failed))
            )

        if recovered:

            self.get_logger().info(
                'SENSOR RECOVERED: '
                + ', '.join(sorted(recovered))
            )

            self.write_log_entry(
                event='SENSOR_RECOVERY',
                overall_status='RECOVERED',
                details=', '.join(sorted(recovered))
            )

        self.failed_sensors = current_failures

        # Report UNKNOWN only once until sensors recover
        if current_failures:

            if self.last_logged_motor_status != 'UNKNOWN':

                self.get_logger().warning(
                    'MOTOR STATUS: UNKNOWN | '
                    'Sensor data unavailable'
                )

                self.write_log_entry(
                    event='MOTOR_STATUS_UNKNOWN',
                    overall_status='UNKNOWN',
                    details='Sensor data unavailable'
                )

                self.last_logged_motor_status = 'UNKNOWN'

    # =============================================
    # 11. OVERALL MOTOR HEALTH ASSESSMENT
    # =============================================

    def evaluate_motor_health(self):

        statuses = [
            self.temperature_status,
            self.vibration_status,
            self.current_status
        ]

        overall_status = determine_motor_status(statuses)

        if overall_status == 'UNKNOWN':
            return

        # Prepare consolidated report
        message = (
            f'MOTOR HEALTH REPORT | '
            f'Temperature: {self.temperature:.2f} C '
            f'[{self.temperature_status}] | '
            f'Vibration: {self.vibration:.2f} mm/s '
            f'[{self.vibration_status}] | '
            f'Current: {self.current:.2f} A '
            f'[{self.current_status}] | '
            f'OVERALL STATUS: {overall_status}'
        )

        # Log using appropriate severity
        if overall_status == 'CRITICAL':

            self.get_logger().error(message)

        elif overall_status == 'WARNING':

            self.get_logger().warning(message)

        else:

            self.get_logger().info(message)

        self.last_logged_motor_status = overall_status

        self.write_log_entry(
            event='MOTOR_HEALTH_REPORT',
            overall_status=overall_status,
            details='Periodic motor health assessment'
        )

    # =============================================
    # 12. SYNCHRONIZED MOTOR REPORT
    # =============================================

    def publish_motor_report(self):

        # Do not generate reports if a sensor has failed
        if self.failed_sensors:
            return

        # Ensure all readings are available
        if (
            self.temperature is None
            or self.vibration is None
            or self.current is None
        ):
            return

        now = time.monotonic()

        # Use the actual timestamp variables declared above
        timestamps = [
            self.last_temperature_time,
            self.last_vibration_time,
            self.last_current_time
        ]

        # Verify that every sensor reading is fresh
        for timestamp in timestamps:

            if timestamp is None:
                return

            if now - timestamp > self.sensor_timeout:
                return

        # All sensors are available and fresh.
        # Generate one consolidated report.
        self.evaluate_motor_health()

    def initialize_csv_log(self):

        file_exists = os.path.isfile(self.csv_file)

        file_is_empty = (
            not file_exists or os.path.getsize(self.csv_file) == 0
        )

        if file_is_empty:

            with open(
                self.csv_file,
                'w',
                newline='',
                encoding='utf-8'
            ) as file:

                writer = csv.writer(file)

                writer.writerow([
                    'Timestamp',
                    'Event',
                    'Temperature',
                    'Temperature_Status',
                    'Vibration',
                    'Vibration_Status',
                    'Current',
                    'Current_Status',
                    'Overall_Status',
                    'Details'
                ])

        self.get_logger().info(
            f'CSV logging initialized: {self.csv_file}'
        )

    def write_log_entry(
        self,
        event,
        overall_status='',
        details=''
    ):

        timestamp = datetime.now().astimezone().isoformat(
            timespec='seconds'
        )

        row = [
            timestamp,
            event,
            self.temperature,
            self.temperature_status,
            self.vibration,
            self.vibration_status,
            self.current,
            self.current_status,
            overall_status,
            details
        ]

        try:

            with open(
                self.csv_file,
                'a',
                newline='',
                encoding='utf-8'
            ) as file:

                writer = csv.writer(file)
                writer.writerow(row)

        except OSError as error:

            self.get_logger().error(
                f'CSV logging failed: {error}'
            )
# =============================================
# 13. MAIN FUNCTION
# =============================================


def main(args=None):

    rclpy.init(args=args)

    node = SensorMonitor()

    try:
        rclpy.spin(node)

    except KeyboardInterrupt:
        node.get_logger().info(
            'Smart Sensor Monitor stopped.'
        )

    finally:
        node.destroy_node()

        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
