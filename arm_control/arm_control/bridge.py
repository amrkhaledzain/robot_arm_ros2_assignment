
import math
import serial
import rclpy

from rclpy.node import Node
from trajectory_msgs.msg import JointTrajectory


class HardwareBridge(Node):

    def __init__(self):
        super().__init__('hardware_bridge')

        # Serial configuration
        self.declare_parameter('serial_port', '/dev/ttyACM0')
        self.declare_parameter('baudrate', 115200)

        # ROS configuration
        self.declare_parameter(
            'servo_joints', ['joint1', 'joint2'])
        self.declare_parameter('offsets_deg', [90.0, 90.0])
        self.declare_parameter('directions', [1, 1])
        self.declare_parameter('min_deg', [45.0, 45.0])
        self.declare_parameter('max_deg', [135.0, 135.0])
        self.declare_parameter('enabled', False)

        self.names = self.get_parameter('servo_joints').value
        self.offsets = self.get_parameter('offsets_deg').value
        self.directions = self.get_parameter('directions').value
        self.mins = self.get_parameter('min_deg').value
        self.maxs = self.get_parameter('max_deg').value

        n = len(self.names)

        if (n != 2 or len(set(self.names)) != 2 or
            any(len(a) != n for a in [
                self.offsets, self.directions,
                self.mins, self.maxs
            ])):
            raise ValueError('Exactly two unique servo joints are required')

        if (any(d not in (-1, 1) for d in self.directions) or
            any(not (0 <= lo <= hi <= 180)
                for lo, hi in zip(self.mins, self.maxs))):
            raise ValueError('Invalid servo configuration')

        # Open Arduino serial connection
        port = self.get_parameter('serial_port').value
        baud = self.get_parameter('baudrate').value

        self.arduino = serial.Serial(
            port=port,
            baudrate=baud,
            timeout=1,
            write_timeout=1
        )

        # Arduino resets when serial port opens
        import time
        time.sleep(2)

        # Subscribe to arm trajectory
        self.sub = self.create_subscription(
            JointTrajectory,
            '/arm_controller/joint_trajectory',
            self.callback,
            10
        )

        self.get_logger().info(
            f'Hardware Bridge ready: {port} at {baud} baud'
        )

    def callback(self, msg):

        if len(msg.points) != 1:
            return

        if len(set(msg.joint_names)) != len(msg.joint_names):
            return

        point = msg.points[0]

        if len(point.positions) != len(msg.joint_names):
            return

        if not all(math.isfinite(x) for x in point.positions):
            return

        positions = dict(zip(msg.joint_names, point.positions))

        if not all(name in positions for name in self.names):
            self.get_logger().warning('Servo joint missing')
            return

        values = []

        for name, offset, direction, lo, hi in zip(
            self.names,
            self.offsets,
            self.directions,
            self.mins,
            self.maxs
        ):

            angle = offset + direction * math.degrees(
                positions[name]
            )

            angle = max(lo, min(hi, angle))

            values.append(int(round(angle)))

        # Safety: dry run until explicitly enabled
        if not self.get_parameter('enabled').value:
            self.get_logger().info(f'DRY RUN: {values}')
            return

        # Send two servo angles to Arduino
        command = f'{values[0]},{values[1]}\n'

        try:
            self.arduino.write(command.encode('ascii'))
            self.arduino.flush()

            self.get_logger().info(
                f'Sent to Arduino: {command.strip()}'
            )

        except serial.SerialException as error:
            self.get_logger().error(f'Serial error: {error}')

    def destroy_node(self):
        if hasattr(self, 'arduino') and self.arduino.is_open:
            self.arduino.close()

        super().destroy_node()


def main(args=None):

    rclpy.init(args=args)

    node = HardwareBridge()

    try:
        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    finally:
        node.destroy_node()

        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
