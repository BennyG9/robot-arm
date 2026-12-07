from launch import LaunchDescription

from launch_ros.actions import Node


def generate_launch_description():

    #node that logs trajectory data
    logger_node = Node(
        package="arm_testing",
        executable="trajectory_logger_node",
        name="trajectory_logger_node",
        output="screen",
    )

    #node that computes vector and norm error statistics 
    analytics_node = Node(
        package="arm_testing",
        executable="trajectory_analysis_node",
        name="trajectory_analysis_node",
        output="screen",
    )


    return LaunchDescription([
        logger_node,
        analytics_node 
    ])
