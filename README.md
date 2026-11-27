# ROS 2 arm assignment — starter
Target: Ubuntu 24.04, ROS 2 Jazzy, Gazebo Harmonic. Includes arm description, simulation launch, GUI trajectory publisher, and configurable micro-ROS bridge. Firmware is **not included**; add your working firmware in `firmware/`. Runtime testing on ROS/Gazebo/hardware remains required. All lengths match the assignment. Geometry thicknesses, masses, joint axes, limits and zero pose are assumed, not measured. `world` is a virtual fixed anchor; all five physical links have visual, collision, inertial properties.

## Install and build
With ROS 2 Jazzy Desktop already installed:
```bash
source /opt/ros/jazzy/setup.bash
sudo apt update
sudo apt install ros-jazzy-ros-gz ros-jazzy-gz-ros2-control ros-jazzy-ros2-controllers ros-jazzy-xacro python3-tk python3-colcon-common-extensions
cd arm_ros2_starter
colcon build --symlink-install
source install/setup.bash
```
Source both setup files in every new terminal, from workspace root.

## Simulation
Terminal 1: `ros2 launch arm_description simulation.launch.py`
Confirm both controllers are active with `ros2 control list_controllers`. If needed, add RobotModel in RViz with description topic `/robot_description`, fixed frame `base_link`. Gazebo is started running.
Terminal 2: `ros2 run arm_control arm_gui` — change sliders and click Send target. The GUI publishes a single four-joint point with duration 2 seconds. Check `/joint_states` for simulated feedback. No hardware required.

## Existing micro-ROS
Start your existing agent using the transport and options that match your firmware. Serial example, if agent already installed: `ros2 run micro_ros_agent micro_ros_agent serial --dev /dev/ttyUSB0` (adjust device and baud to match firmware).
Discover the actual subscription with `ros2 topic list -t` and `ros2 topic info /YOUR_TOPIC -v`. Default bridge assumption: `/servo_angles`, `std_msgs/msg/Int32MultiArray`, two angles in degrees, joint1 then joint2, zero offset at 90 degrees. Supported array types: int32, int16, float32, float64. If the actual message is custom or PWM rather than degrees, modify the bridge accordingly. Defaults use reliable ROS QoS; verify compatibility with the subscriber.

Terminal 3 (dry run; no hardware commands):
```bash
ros2 run arm_control hardware_bridge --ros-args -p servo_topic:=/servo_angles -p array_type:=int32
```
Move GUI sliders and check logs. Once topic, message type, order, neutral positions, servo directions, safe limits and wiring are verified, with servos unloaded and powered safely, enable by running:
```bash
ros2 param set /hardware_bridge enabled true
```
Disable with `ros2 param set /hardware_bridge enabled false`. Disabling only stops new commands; it is not a physical emergency stop. Use an accessible power disconnect. Firmware should enforce its own limits. Other bridge parameters must be supplied at startup (restart bridge to change). For a different number of servo joints, also set matching-length offsets_deg, directions, min_deg, max_deg. Default safe trial range is 45 to 135 degrees, not a verified hardware limit.

The hardware bridge intentionally accepts one trajectory point only (GUI format) and sends the target immediately; the simulation interpolates over 2 seconds. Matching targets do not imply synchronized physical motion or real feedback. For timed hardware trajectories implement interpolation or compatible servo firmware. Do not publish dummy hardware feedback to `/joint_states`, since simulated state is used for RViz.

## Submission checklist
- [ ] Build and launch on your Jazzy machine; confirm Gazebo and RViz move together.
- [ ] Verify actual firmware message type/topic, add firmware and board pin mapping table.
- [ ] Demonstrate at least 2 physical servos with the same GUI command.
- [ ] Replace placeholder maintainer info; upload repository and submit its link.

## Wiring table (fill in actual values)
| Board pin | Servo |
|---|---|
| TBD | joint1 signal |
| TBD | joint2 signal |
Use a suitable external servo supply and common ground with the board; do not draw servo power from an unsuitable MCU regulator.

References: https://control.ros.org/jazzy/doc/gz_ros2_control/doc/index.html ; https://docs.ros.org/en/jazzy/Tutorials/Intermediate/URDF/Building-a-Visual-Robot-Model-with-URDF-from-Scratch.html
