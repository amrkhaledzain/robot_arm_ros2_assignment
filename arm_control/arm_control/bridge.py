import math
import rclpy
from rclpy.node import Node
from std_msgs.msg import Int32MultiArray, Int16MultiArray, Float32MultiArray, Float64MultiArray
from trajectory_msgs.msg import JointTrajectory

TYPES = {'int32': Int32MultiArray, 'int16': Int16MultiArray,
         'float32': Float32MultiArray, 'float64': Float64MultiArray}

class HardwareBridge(Node):
    def __init__(self):
        super().__init__('hardware_bridge')
        self.declare_parameter('servo_topic', '/servo_angles')
        self.declare_parameter('array_type', 'int32')
        self.declare_parameter('servo_joints', ['joint1', 'joint2'])
        self.declare_parameter('offsets_deg', [90.0, 90.0])
        self.declare_parameter('directions', [1, 1])
        self.declare_parameter('min_deg', [45.0, 45.0])
        self.declare_parameter('max_deg', [135.0, 135.0])
        self.declare_parameter('enabled', True)
        self.names = self.get_parameter('servo_joints').value
        self.offsets = self.get_parameter('offsets_deg').value
        self.directions = self.get_parameter('directions').value
        self.mins = self.get_parameter('min_deg').value
        self.maxs = self.get_parameter('max_deg').value
        n = len(self.names)
        if not n or len(set(self.names)) != n or any(len(a) != n for a in
                [self.offsets, self.directions, self.mins, self.maxs]):
            raise ValueError('Servo parameter arrays must have matching lengths and unique joints')
        if any(d not in (-1, 1) for d in self.directions) or any(
                not (0 <= lo <= hi <= 180) for lo, hi in zip(self.mins, self.maxs)):
            raise ValueError('Invalid servo direction or degree bounds')
        self.kind = self.get_parameter('array_type').value
        self.msg_type = TYPES[self.kind]
        self.pub = self.create_publisher(self.msg_type, self.get_parameter('servo_topic').value, 10)
        self.sub = self.create_subscription(JointTrajectory,
            '/arm_controller/joint_trajectory', self.callback, 10)
        self.get_logger().info('Bridge ready; hardware disabled by default. Check calibration before enabling.')

    def callback(self, msg):
        if len(msg.points) != 1 or len(set(msg.joint_names)) != len(msg.joint_names):
            self.get_logger().warning('Only a single point and unique joint names are supported')
            return
        p = msg.points[0]
        if len(p.positions) != len(msg.joint_names) or not all(math.isfinite(x) for x in p.positions):
            self.get_logger().warning('Invalid positions')
            return
        positions = dict(zip(msg.joint_names, p.positions))
        if not all(name in positions for name in self.names):
            self.get_logger().warning('Required hardware joint missing')
            return
        values = []
        for name, offset, direction, lo, hi in zip(self.names, self.offsets,
                self.directions, self.mins, self.maxs):
            angle = offset + direction * math.degrees(positions[name])
            angle = max(lo, min(hi, angle))
            values.append(int(round(angle)) if self.kind.startswith('int') else float(angle))
        if not self.get_parameter('enabled').value:
            self.get_logger().info(f'DRY RUN (not published): {values}')
            return
        out = self.msg_type()
        out.data = values
        self.pub.publish(out)
        self.get_logger().info(f'Servo target: {values}')

def main():
    rclpy.init()
    node = HardwareBridge()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
