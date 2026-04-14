import os
from launch import LaunchDescription
from launch.conditions import IfCondition
from launch_ros.actions import Node, PushRosNamespace
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.substitutions import Command, LaunchConfiguration, PythonExpression, FindExecutable, PathJoinSubstitution
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.parameter_descriptions import ParameterValue
from ament_index_python.packages import get_package_share_directory

def include_lidar(pkg_name, launch_file, enable_lidar, lidar_type, expected_type):
    return IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory(pkg_name),
                'launch',
                launch_file
            )
        ),
        condition=IfCondition(
            PythonExpression([
                "'", enable_lidar, "' == 'true' and '",
                lidar_type, "' == '", expected_type, "'"
            ])
        )
    )

def generate_launch_description():
    port_name_arg = LaunchConfiguration('port_name')
    namespace = LaunchConfiguration('namespace')
    lidar_type = LaunchConfiguration('lidar_type')
    enable_lidar = LaunchConfiguration('enable_lidar')

    urdf_file = os.path.join(
        get_package_share_directory('mercury_l1_description'),
        'urdf',
        'mercury_l1.urdf'
    )

    robot_description_content = ParameterValue(
        Command([
            FindExecutable(name='xacro'),
            ' ',
            urdf_file,
            ' namespace:=',
            PythonExpression(['"', namespace, '" + "/" if "', namespace, '" != "" else ""']),
        ]),
        value_type=str
    )

    declare_port_name_arg = DeclareLaunchArgument(
        'port_name', 
        default_value='/dev/l1_controller',
        description='port name, e.g. /dev/ttyACM0'
    )

    declare_namespace_arg = DeclareLaunchArgument(
        'namespace',
        default_value='',
        description='Namespace for nodes'
    )

    declare_enable_lidar_arg = DeclareLaunchArgument(
        'enable_lidar',
        default_value='true',
        description='Whether to launch lidar drivers'
    )

    declare_lidar_type_arg = DeclareLaunchArgument(
        'lidar_type',
        default_value='mid360',
        description='Lidar type: mid360'
    )

    ns_action = PushRosNamespace(namespace)

    mercury_l1_node = Node(
        package='mercury_l1_base',
        executable='mercury_l1_node',
        name='mercury_l1_node',
        output='screen',
        parameters=[{
            'port_name': port_name_arg,
            'namespace': namespace,             
        }],
        remappings=[('cmd_vel', '/cmd_vel')]
    )

    joint_state_pub = Node(
        package='joint_state_publisher',
        executable='joint_state_publisher',
        name='joint_state_publisher'
    )

    robot_state_pub = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        parameters=[{'robot_description': robot_description_content}],
        output='screen'
    )

    lidar_launchs = [
        include_lidar('livox_ros_driver2', 'MID360_launch.py', enable_lidar, lidar_type, 'mid360'),
    ]

    return LaunchDescription(
        [
            declare_port_name_arg,
            declare_namespace_arg,
            declare_enable_lidar_arg,
            declare_lidar_type_arg,
            ns_action,
            mercury_l1_node,
            joint_state_pub,
            robot_state_pub,
            *lidar_launchs,
        ]
    )
