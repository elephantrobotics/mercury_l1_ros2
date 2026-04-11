import os
from launch import LaunchDescription
from launch_ros.actions import Node,PushRosNamespace
from launch_ros.parameter_descriptions import ParameterValue
from launch.conditions import IfCondition
from launch.actions import DeclareLaunchArgument
from launch.substitutions import Command,LaunchConfiguration
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    use_rviz = LaunchConfiguration('use_rviz', default='true')

    rviz_config_dir = os.path.join(
        get_package_share_directory('mercury_l1_description'),
        'rviz',
        'mercury_l1_display.rviz')

    urdf_file = os.path.join(
        get_package_share_directory('mercury_l1_description'),
        'urdf',
        'mercury_l1.urdf'
    )

    robot_description_content = ParameterValue(
        Command([
            'xacro ',
            urdf_file
        ]),
        value_type=str
    )

    return LaunchDescription([
        Node(
            package='joint_state_publisher',
            executable='joint_state_publisher',
            name='joint_state_publisher'
        ),

        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            parameters=[{'robot_description': robot_description_content}]
        ),
        
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            arguments=['-d', rviz_config_dir],
            condition=IfCondition(use_rviz),
            output='screen')

    ])
