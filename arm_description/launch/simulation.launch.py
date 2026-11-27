from pathlib import Path
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, RegisterEventHandler
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
import xacro


def generate_launch_description():
    share = Path(get_package_share_directory('arm_description'))
    gz_share = Path(get_package_share_directory('ros_gz_sim'))
    description = xacro.process_file(str(share/'urdf/arm.urdf.xacro'),
        mappings={'controllers_file': str(share/'config/controllers.yaml')}).toxml()
    gz = IncludeLaunchDescription(PythonLaunchDescriptionSource(str(gz_share/'launch/gz_sim.launch.py')),
        launch_arguments={'gz_args': '-r ' + str(share/'worlds/arm_world.sdf')}.items())
    rsp = Node(package='robot_state_publisher', executable='robot_state_publisher',
        parameters=[{'robot_description': description, 'use_sim_time': True}], output='screen')
    clock = Node(package='ros_gz_bridge', executable='parameter_bridge',
        arguments=['/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock'], output='screen')
    spawn = Node(package='ros_gz_sim', executable='create',
        arguments=['-world', 'arm_world', '-name', 'assignment_arm', '-topic', '/robot_description'], output='screen')
    jsb = Node(package='controller_manager', executable='spawner',
        arguments=['joint_state_broadcaster', '--controller-manager-timeout', '60'], output='screen')
    arm = Node(package='controller_manager', executable='spawner',
        arguments=['arm_controller', '--controller-manager-timeout', '60'], output='screen')
    rviz = Node(package='rviz2', executable='rviz2',
        arguments=['-d', str(share/'config/arm.rviz')], parameters=[{'use_sim_time': True}])
    return LaunchDescription([gz, rsp, clock, rviz,
        RegisterEventHandler(OnProcessExit(target_action=spawn, on_exit=[jsb])),
        RegisterEventHandler(OnProcessExit(target_action=jsb, on_exit=[arm])), spawn])
