import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
import xacro


def _launch_setup(context):
    package_share = get_package_share_directory('pincher_description')
    xacro_file = os.path.join(package_share, 'urdf', 'robot.xacro')
    rviz_config = os.path.join(package_share, 'rviz', 'pincher.rviz')

    robot_variant = LaunchConfiguration('robot_variant').perform(context).lower()
    use_meshes = LaunchConfiguration('use_meshes').perform(context).lower()
    show_kit = LaunchConfiguration('show_kit').perform(context).lower()

    robot_description = xacro.process_file(
        xacro_file,
        mappings={
            'robot_variant': robot_variant,
            'use_meshes': use_meshes,
            'show_kit': show_kit,
        },
    ).toxml()

    return [
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            output='screen',
            parameters=[{
                'robot_description': robot_description,
                'publish_frequency': 30.0,
            }],
        ),
        Node(
            package='joint_state_publisher_gui',
            executable='joint_state_publisher_gui',
            name='joint_state_publisher_gui',
            output='screen',
            parameters=[{
                'robot_description': robot_description,
                'rate': 30,
                'publish_default_positions': True,
                'use_mimic_tags': True,
            }],
        ),
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            output='screen',
            arguments=['-d', rviz_config],
            additional_env={'QT_QPA_PLATFORM': 'xcb'},
        ),
    ]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('robot_variant', default_value='bioloid'),
        DeclareLaunchArgument('use_meshes', default_value='true'),
        DeclareLaunchArgument('show_kit', default_value='true'),
        OpaqueFunction(function=_launch_setup),
    ])
