from setuptools import setup

package_name = 'arm_testing'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='bg99',
    maintainer_email='bennygoldstein99@gmail.com',
    description='TODO: Package description',
    license='TODO: License declaration',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            "linear_trajectory_test_node = arm_testing.linear_trajectory_test_node:main",
            "trajectory_logger_node = arm_testing.trajectory_logger_node:main",
            "pid_tuning_node = arm_testing.pid_tuning_node:main",
            "trajectory_analysis_node = arm_testing.trajectory_analysis_node:main",
        ],
    },
)
