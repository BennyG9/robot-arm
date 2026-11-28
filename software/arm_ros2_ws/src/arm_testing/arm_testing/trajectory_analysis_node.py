import rclpy
from rclpy.node import Node
from ament_index_python.packages import get_package_prefix

from pathlib import Path
import numpy as np


class TrajectoryAnalysis(Node):

    def __init__(self):
        super().__init__('trajectory_analysis')

        #Directory Path for Trajectory Data
        WORKSPACE_ROOT = self.get_workspace_root()
        self.DATA_DIR = WORKSPACE_ROOT / 'data' / 'trajectory_tests'
        self.DATA_DIR.mkdir(parents=True, exist_ok=True)


        self.get_logger().info("Trajectory Analysis Initiated")
        pass




    #generate normalized parameterization of data by arc length
    def arc_length_param(self, data):
        data = np.array(data)

        #arc length accumulation
        arc_length_acc = np.zeros((1, data.shape[1]))

        #iterate through each point, starting w/ second
        for path_index in range(1, len(arc_length_acc)):
            #linear distance between current point and last point 
            dX = np.linalg.norm(data[:,path_index] - data[:,path_index-1])

            #accumulate arc length
            arc_length_acc[path_index] = arc_length_acc[path_index-1] + dX
            pass

        #grab arc length and normalize parameters 
        arc_length = arc_length_acc[-1]
        params = arc_length_acc / arc_length

        return params, arc_length




    #grab from data dir, not sure if needed
    def get_trajectory_data(self, trajectory_id):
        return 0

    def get_workspace_root(self):
        package_prefix = Path(get_package_prefix('arm_testing'))
        for path in package_prefix.parents:
            if (path / 'src').is_dir() and (path / 'install').is_dir():
                return path
        raise RuntimeError("Could not locate ROS workspace root dir")    
pass



def main():
    rclpy.init()
    node = TrajectoryAnalysis()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()
