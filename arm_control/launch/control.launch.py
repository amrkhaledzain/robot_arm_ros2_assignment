from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node, SetParameter
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    serial_dev = LaunchConfiguration('serial_dev')
    servo_topic = LaunchConfiguration('servo_topic')

    declare_serial_dev = DeclareLaunchArgument(
        'serial_dev',
        default_value='/dev/ttyACM0',
        description='Serial port for micro-ROS agent',
    )

    declare_servo_topic = DeclareLaunchArgument(
        'servo_topic',
        default_value='/servo_angles',
        description='Topic published by hardware_bridge to STM32',
    )

    simulation_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            PathJoinSubstitution([
                FindPackageShare('arm_description'),
                'launch',
                'simulation.launch.py',
            ])
        ])
    )

    arm_gui_node = Node(
        package='arm_control',
        executable='arm_gui',
        name='arm_gui',
        output='screen',
    )

    hardware_bridge_node = Node(
        package='arm_control',
        executable='hardware_bridge',
        name='hardware_bridge',
        output='screen',
        parameters=[{
            'servo_topic': servo_topic,
            'enabled': True,
        }],
    )

    enable_bridge_param = TimerAction(
        period=1.5,
        actions=[
            SetParameter(name='enabled', value=True),
        ],
    )

    micro_ros_agent = ExecuteProcess(
        cmd=[
            'ros2', 'run', 'micro_ros_agent', 'micro_ros_agent',
            'serial', '--dev', serial_dev,
        ],
        output='screen',
    )

    return LaunchDescription([
        declare_serial_dev,
        declare_servo_topic,
        simulation_launch,
        #arm_gui_node,
        hardware_bridge_node,
        enable_bridge_param,
        #micro_ros_agent,
    ])