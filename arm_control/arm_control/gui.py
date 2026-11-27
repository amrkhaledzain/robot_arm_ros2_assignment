import math
import tkinter as tk
import rclpy
from rclpy.node import Node
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint

NAMES = ['joint1', 'joint2', 'joint3', 'joint4']
TOPIC = '/arm_controller/joint_trajectory'

class ArmGUI(Node):
    def __init__(self):
        super().__init__('arm_gui')
        self.pub = self.create_publisher(JointTrajectory, TOPIC, 10)
        self.window = tk.Tk()
        self.window.title('ROS 2 Arm Controller')
        self.sliders = []
        for name in NAMES:
            slider = tk.Scale(self.window, from_=-45, to=45, orient='horizontal',
                label=name + ' (joint degrees)', length=350)
            slider.set(0)
            slider.pack(padx=12, pady=4)
            self.sliders.append(slider)
        tk.Button(self.window, text='Send target', command=self.send).pack(pady=8)
        tk.Button(self.window, text='Reset sliders (not sent)', command=self.reset).pack(pady=4)
        self.status = tk.Label(self.window, text='No command sent')
        self.status.pack(pady=8)
        self.window.after(100, self.tick)

    def reset(self):
        for slider in self.sliders:
            slider.set(0)

    def send(self):
        if self.pub.get_subscription_count() == 0:
            self.status.config(text='No trajectory subscribers found')
            return
        msg = JointTrajectory()
        msg.joint_names = NAMES
        point = JointTrajectoryPoint()
        point.positions = [math.radians(s.get()) for s in self.sliders]
        point.time_from_start.sec = 2
        msg.points = [point]
        self.pub.publish(msg)
        self.status.config(text='Sent: ' + str([s.get() for s in self.sliders]))

    def tick(self):
        if rclpy.ok():
            rclpy.spin_once(self, timeout_sec=0)
            self.window.after(100, self.tick)
        else:
            self.window.quit()

def main():
    rclpy.init()
    node = ArmGUI()
    try:
        node.window.mainloop()
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
