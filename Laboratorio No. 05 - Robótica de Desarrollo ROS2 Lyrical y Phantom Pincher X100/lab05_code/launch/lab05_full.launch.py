import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    control_share = get_package_share_directory('pincher_control')
    pincher_launch = PythonLaunchDescriptionSource(
        os.path.join(control_share, 'launch', 'pincher_system.launch.py')
    )

    return LaunchDescription([
        DeclareLaunchArgument('motor_model', default_value='ax12a'),
        DeclareLaunchArgument('robot_variant', default_value='bioloid'),
        DeclareLaunchArgument('show_kit', default_value='true'),
        DeclareLaunchArgument('use_hardware', default_value='false'),
        DeclareLaunchArgument('port', default_value='/dev/ttyUSB0'),
        DeclareLaunchArgument('baudrate', default_value='1000000'),
        DeclareLaunchArgument('start_gui', default_value='false'),
        DeclareLaunchArgument('start_rviz', default_value='true'),
        DeclareLaunchArgument('use_meshes', default_value='true'),
        DeclareLaunchArgument('web_port', default_value='5050'),
        IncludeLaunchDescription(
            pincher_launch,
            launch_arguments={
                'motor_model': LaunchConfiguration('motor_model'),
                'robot_variant': LaunchConfiguration('robot_variant'),
                'show_kit': LaunchConfiguration('show_kit'),
                'use_hardware': LaunchConfiguration('use_hardware'),
                'port': LaunchConfiguration('port'),
                'baudrate': LaunchConfiguration('baudrate'),
                'start_gui': LaunchConfiguration('start_gui'),
                'start_rviz': LaunchConfiguration('start_rviz'),
                'use_meshes': LaunchConfiguration('use_meshes'),
            }.items(),
        ),
        Node(
            package='lab05_code',
            executable='web_studio',
            name='lab05_web_studio',
            output='screen',
            parameters=[{
                'port': ParameterValue(LaunchConfiguration('web_port'), value_type=int),
            }],
        ),
    ])
