import rclpy
from rclpy.node import Node
from ament_index_python.packages import get_package_prefix

from pathlib import Path
import numpy as np
from array import array

from arm_interfaces.srv import DataAnalysis


class TrajectoryAnalysis(Node):

    def __init__(self):
        super().__init__('trajectory_analysis')

        #Directory Path for Trajectory Data
        WORKSPACE_ROOT = self.get_workspace_root()
        self.DATA_DIR = WORKSPACE_ROOT / 'data' / 'trajectory_tests'
        self.DATA_DIR.mkdir(parents=True, exist_ok=True)

        #trajectory analysis srv
        self.analysis_srv = self.create_service(
            DataAnalysis,
            "trajectory_analysis",
            self.trajectory_analysis_callback
        )

        self.get_logger().info("Trajectory Analysis Initiated")
        pass


    #service callback
    def trajectory_analysis_callback(self, request, response):
        #reshape data from service request (N, 3)
        data1 = np.reshape(request.data1.data, (-1, 3))
        data2 = np.reshape(request.data2.data, (-1, 3))

        #get arc length parameterizations 
        param1, arc_length1 = self.arc_length_param(data1)
        param2, arc_length2 = self.arc_length_param(data2)

        #get errors
        vec_errors = self.vector_errors(data1, param1, data2, param2)
        norm_errors = self.norm_errors(data1, param1, data2, param2, vector_errors=vec_errors)

        #get vector and norm stats
        vec_stats = self.get_stats(vec_errors)
        norm_stats = self.get_stats(norm_errors)

        #get norm stats and pack into service response
        for stat_name, stat in norm_stats.items():
            response.stat_names.append(stat_name)
            response.norm_stats.append(stat)
            pass

        #get vector stats and pack into service response, match norm stats order
        response.vector_stats = [0.0] * (len(response.stat_names) * 3)
        for stat_name, vec_stat in vec_stats.items():
            stat_index = response.stat_names.index(stat_name) * 3
            response.vector_stats[(stat_index) : (stat_index)+3] = array('d', vec_stat)
            pass
        
        return response


    #generate normalized parameterization of data by arc length
    def arc_length_param(self, data):
        data = np.array(data)

        #arc length accumulation
        arc_length_acc = np.zeros((data.shape[0],))

        #iterate through each point, starting w/ second
        for path_index in range(1, len(arc_length_acc)):
            #linear distance between current point and last point 
            dX = np.linalg.norm(data[path_index, :] - data[path_index-1, :])

            #accumulate arc length
            arc_length_acc[path_index] = arc_length_acc[path_index-1] + dX
            pass

        #grab arc length and normalize parameters 
        arc_length = arc_length_acc[-1]
        params = arc_length_acc / arc_length

        return params, arc_length


    #returns norm error function for data with normal parameterization 
    def norm_errors(self, data1, param1, data2, param2, vector_errors=None):
        #get vector-valued errors
        if(vector_errors is None):
            vector_errors = self.vector_errors(data1, param1, data2, param2)

        #calculate norm at each point
        errors = np.linalg.norm(vector_errors, axis=1)

        return errors


    #returns vector-valued error function for data with normal parameterization 
    def vector_errors(self, data1, param1, data2, param2):

        #make data1 the longer dataset
        if(data1.shape[0] < data2.shape[0]):
            data_temp = data1
            data1 = data2
            data2 = data_temp

            param_temp = param1
            param1 = param2
            param2 = param_temp

        #init errors
        errors = np.zeros(data1.shape)

        #index for shorter set
        index_d2 = 0

        #iterate over entirety of data1
        for index_d1 in range(0, data1.shape[0]):

            #cut off stationary end points
            if(index_d1 > 0 and param1[index_d1] == 1 and param1[index_d1-1] == 1):
                errors = errors[0:(index_d1-1), :]
                return errors

            #current data1 point
            data1_point = data1[index_d1, :]

            #get 2 closest points in data2 (1 each side)
            data1_param = param1[index_d1]
            while(True):
                #get parameters 
                data2_param1 = param2[index_d2]
                data2_param2 = param2[index_d2+1]

                #stop when data1 param is between data2 params (inclusive)
                if(data1_param >= data2_param1 and data1_param <= data2_param2):
                    break

                #else iterate data2 index
                else:
                    index_d2 += 1

            #linearly interpolate point in data2
            data2_loc_slope = (data2[index_d2+1, :] - data2[index_d2, :]) / (data2_param2 - data2_param1)
            ds = data1_param - data2_param1
            data2_interpolated_point = data2[index_d2, :] + (ds * data2_loc_slope)

            #compute and store vector error
            error = data1_point - data2_interpolated_point
            errors[index_d1, :] = error[:]
            pass

        return errors


    #stuffs relevant stats into stats object
    def get_stats(self, data):

        #calculate stats
        mae = np.mean(np.abs(data), axis=0)
        mean = np.mean(data, axis=0)
        std = np.std(data, axis=0, ddof=0)
        variance = std**2
        minimum = np.min(data, axis=0)
        maximum = np.max(data, axis=0)
        pct95 = np.percentile(np.abs(data), 95, axis=0)
        iqr = np.percentile(np.abs(data), 75, axis=0) - np.percentile(np.abs(data), 25, axis=0)

        #stuff dict
        stats = {
            "mae": mae,
            "mean": mean,
            "std": std,
            "variance": variance,
            "min": minimum,
            "max": maximum,
            "pct95": pct95,
            "iqr": iqr
        }        

        return stats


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
