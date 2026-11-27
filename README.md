# ROS 2 arm assignment — starter

Target: Ubuntu 24.04, ROS 2 Jazzy, Gazebo Harmonic. Includes arm description, simulation launch, GUI trajectory publisher, and configurable micro-ROS bridge. Add your working firmware in `firmware/`. Runtime testing on ROS/Gazebo/hardware remains required. All lengths match the assignment. Geometry thicknesses, masses, joint axes, limits and zero pose are assumed, not measured. `world` is a virtual fixed anchor; all five physical links have visual, collision, inertial properties.

## Install and build

With ROS 2 Jazzy Desktop already installed:

```bash
source /opt/ros/jazzy/setup.bash
sudo apt update
sudo apt install ros-jazzy-ros-gz ros-jazzy-gz-ros2-control ros-jazzy-ros2-controllers ros-jazzy-xacro python3-tk python3-colcon-common-extensions
cd ~/ros2_ws   # أو مسار الـ workspace الخاصة بك
colcon build --symlink-install
source install/setup.bash
```

Source both setup files in every new terminal, from workspace root.

## Full launch (Simulation + GUI + Bridge + micro-ROS Agent)

Ensure `launch/control.launch.py` exists inside `arm_control` and is registered in `setup.py`:

```bash
ros2 launch arm_control control.launch.py
```

This launches:

- `arm_description` simulation (`simulation.launch.py`) with Gazebo and RViz.
- `arm_gui` to adjust sliders and click **Send target** (publishes a single four-joint point with duration 2 seconds).
- `hardware_bridge` configured with `/servo_angles` and `enabled:=True` (with a `TimerAction` + `SetParameter` safeguard).
- `micro_ros_agent` over serial on `/dev/ttyACM0` (override with `serial_dev:=/dev/ttyUSB0` or `servo_topic:=/servo_angle` if needed).

Confirm both controllers are active with `ros2 control list_controllers`, and check `/joint_states` for simulated feedback.

## Standalone commands & micro-ROS verification

If you run nodes separately or inspect topics:

- `ros2 topic list -t` and `ros2 topic info /servo_angles -v`
- Default bridge assumption: `/servo_angles`, `std_msgs/msg/Int32MultiArray`, two angles in degrees (`joint1` then `joint2`), zero offset at 90 degrees. Supported array types: `int32`, `int16`, `float32`, `float64`.
- Toggle publishing dynamically if needed:

```bash
ros2 param set /hardware_bridge enabled true
ros2 param set /hardware_bridge enabled false
```

Disabling only stops new commands; it is not a physical emergency stop. Use an accessible power disconnect. Firmware should enforce its own limits. Other bridge parameters must be supplied at startup (restart bridge to change). For a different number of servo joints, also set matching-length `offsets_deg`, `directions`, `min_deg`, `max_deg`. Default safe trial range is 45 to 135 degrees, not a verified hardware limit.

The hardware bridge intentionally accepts one trajectory point only (GUI format) and sends the target immediately; the simulation interpolates over 2 seconds. Matching targets do not imply synchronized physical motion or real feedback. For timed hardware trajectories implement interpolation or compatible servo firmware. Do not publish dummy hardware feedback to `/joint_states`, since simulated state is used for RViz.

## Submission checklist

- [x] Build and launch on your Jazzy machine; confirm Gazebo and RViz move together.
- [ ] Verify actual firmware message type/topic, add firmware and board pin mapping table.
- [ ] Demonstrate at least 2 physical servos with the same GUI command.
- [ ] Replace placeholder maintainer info; upload repository and submit its link.

## Wiring table

| Board pin | Servo |
|---|---|
| `PB6` | `joint1` signal |
| `PA7` | `joint2` signal |

Use a suitable external servo supply and common ground with the board; do not draw servo power from an unsuitable MCU regulator.
