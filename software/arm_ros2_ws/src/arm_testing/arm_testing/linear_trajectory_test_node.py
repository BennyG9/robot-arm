import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient

from arm_interfaces.srv import RobotParameters 
from arm_interfaces.srv import Calibrate 
from arm_interfaces.srv import Home
from arm_interfaces.srv import GetTrajectory
from arm_interfaces.srv import Log
from arm_interfaces.srv import DataAnalysis

from arm_interfaces.msg import JointStates 
from arm_interfaces.msg import JointTargets

from arm_interfaces.action import FollowTrajectory 

from kinematics.forward_kinematics import forward_kinematics 
from trajectory.angles_to_path import angles_to_path

import time
import curses
import numpy as np
rng = np.random.default_rng()


class LinearTrajectoryTest(Node):

    stability_time_constant = 2.

    def __init__(self):
        super().__init__("linear_trajectory_test_node")

        #Get Robot Parameters 
        self.parameters_client = self.create_client(RobotParameters, "robot_parameters")
        while(not self.parameters_client.wait_for_service(timeout_sec=1.0)):
            self.get_logger().info("Waiting for robot parameters service...")
        self.parameters = {}
        request = RobotParameters.Request()
        future = self.parameters_client.call_async(request)
        rclpy.spin_until_future_complete(self, future)
        parameter_data = future.result()
        if(parameter_data is None):
            self.get_logger().error("Failed to retreive robot parameters")
        for i in range(len(parameter_data.names)):
            self.parameters[parameter_data.names[i]] = float(parameter_data.parameters[i])

        #Calibration
        self.calibrate_client = self.create_client(Calibrate, "calibrate")

        #Homing
        self.home_client = self.create_client(Home, "home")

        #Trajectory Logging
        self.logging_client = self.create_client(Log, "start_logger")

        #Trajectory Analysis
        self.analysis_client = self.create_client(DataAnalysis, "trajectory_analysis")
        self.last_trajectory_stats = {}

        #Trajectory Generation + Execution
        self.traj_client = self.create_client(GetTrajectory, "get_trajectory")
        self._trajectory_client = ActionClient(
            self,
            FollowTrajectory,
            'follow_trajectory'
        )
        self.trajectory_active = False

        #Joint state subscriber 
        self.joint_sub = self.create_subscription(JointStates, "joint_states", self.joint_states_callback, 10)
        self.current_angles = [0., 0., 0.]
        self.last_zero_update = None
        self.stable = True

        #Joint Targets publisher
        self.joint_pub = self.create_publisher(JointTargets, 'joint_targets', 10)

        #Test Variables 
        self.max_tests = 10
        self.max_increment = 5
        self.num_tests = 1
        self.tests_left = 0
        self.testing_active = False

        #Main Loop
        self.timer = self.create_timer(0.01, self.timer_callback)

        self.get_logger().info("Linear Trajectory Test Initiated")

        self.startup()
        pass


    #initialize variables and setup robot
    def startup(self):
        # calibrate
        #self.calibrate() 

        # home
        #self.home()                        #test whether delay needs to be added
        pass

    def home(self):
        request = Home.Request()
        self.home_client.call_async(request)
        pass

    def calibrate(self):
        request = Calibrate.Request()
        self.calibrate_client.call_async(request)
        pass

    def elbow_down_init(self):
        #choose arbitrary starting point in elbow down configuration
        elbow_down_angles = [0.0, 45.0, -90.0] 

        #publish joint targets message
        msg = JointTargets()
        msg.base = elbow_down_angles[0]
        msg.shoulder = elbow_down_angles[1]
        msg.elbow = elbow_down_angles[2]
        self.joint_pub.publish(msg)
        pass

    #call log service
    def start_logger(self, trajectory):
        request = Log.Request()
        request.trajectory = trajectory
        log_future = self.logging_client.call_async(request)
        log_future.add_done_callback(self.log_done_callback)
        pass

    #callback for when log node is done logging
    def log_done_callback(self, future):
        response = future.result()

        #warn if returned without actually logging
        if(not response.success):
            self.get_logger.warn("Unable to log trajectory")
            return

        #get and reshape trajectory data, get rid of timestamps
        trajectory_data = np.reshape(response.data.data, (-1, 4))[:, 0:3]
        planned_data = np.degrees(np.array(response.planned_trajectory.angles).reshape(3, -1).T)

        #call analysis service for joint space data
        request = DataAnalysis.Request()
        request.data1.data = trajectory_data.flatten().tolist()
        request.data2.data = planned_data.flatten().tolist()
        analysis_future1 = self.analysis_client.call_async(request)
        analysis_future1.trajectory_space = "joint"
        analysis_future1.add_done_callback(self.analysis_callback)

        #call analysis service for cartesian space data
        request = DataAnalysis.Request()
        request.data1.data = angles_to_path(trajectory_data, self.parameters).flatten().tolist()
        request.data2.data = angles_to_path(planned_data, self.parameters).flatten().tolist()
        analysis_future2 = self.analysis_client.call_async(request)
        analysis_future2.trajectory_space = "cartesian"
        analysis_future2.add_done_callback(self.analysis_callback)

        pass

    #grabs data analytics from service response
    def analysis_callback(self, future):
        response = future.result()

        vec_stats = {}
        norm_stats = {}

        #pull stats from analysis service response
        for i in range(len(response.stat_names)):
            norm_stats[response.stat_names[i]] = response.norm_stats[i]
            vec_stats[response.stat_names[i]] = response.vector_stats[3*i : 3*(i+1)]
            pass

        #save stats
        self.last_trajectory_stats[future.trajectory_space + "_space"] = {
            "norm_stats": norm_stats,
            "vector_stats": vec_stats,
        }
        pass


    #subscriber callback for JointStates
    def joint_states_callback(self, msg):
        #save angles 
        new_angles = [msg.base, msg.shoulder, msg.elbow]

        #angle gradient 
        DQ = np.array(new_angles) - np.array(self.current_angles)

        #set last_zero_update flag to current time if angles NOT changing
        if(not any(DQ)):                                                             #might need to allow for floating point errors, tiny fluctuations?

            #only update if they were changing on last update
            if(self.last_zero_update == None):
                self.last_zero_update = time.monotonic()

        #set last_zero_update flag to None if published angles ARE changing 
        else:
            self.last_zero_update = None
            pass

        #save angles 
        self.current_angles = new_angles
        pass


    # 100 Hz loop, set stability flag
    def timer_callback(self):
        #Stability Flag
        #unstable if actively requesting/executing trajectory
        if(self.trajectory_active):
            self.stable = False
        #unstable if angles are actively changing 
        elif(self.last_zero_update == None):
            self.stable = False
        #set to stable if last zero was long enough ago 
        elif(time.monotonic() - self.last_zero_update > self.stability_time_constant):
            self.stable = True

        #Testing State Machine 
        if(self.testing_active):
            #if robot is in a stable state 
            if(self.stable):
                #still tests left to do 
                if(self.tests_left > 0):
                    self.random_trajectory()
                    self.tests_left -= 1
                #tests are done
                else:
                    self.testing_active = False
            #if robot is not in a stable state 
            else:
                pass #wait 
            pass
        pass

    #start request + execution chain for trajectory with randomized end point 
    def random_trajectory(self):
        #trajectory flag
        self.trajectory_active = True

        #stuff trajectory data request 
        request = GetTrajectory.Request()
        request.trajectory_type = "linear"
        request.starting_angles = (np.radians(self.current_angles).astype(float)).tolist()
        request.pos1 = self.get_end_coordinates(self.current_angles)
        request.pos2 = self.get_end_coordinates(self.random_angles())
        request.radius = 0.
        request.resolution = 500

        #call new function when data received 
        future = self.traj_client.call_async(request)
        future.add_done_callback(self.trajectory_data_request_callback)
        pass

    #trajectory data received 
    def trajectory_data_request_callback(self, future):
        #get trajectory data from future
        trajectory = future.result().trajectory
        trajectory.time_parameterization_function = [dt + 0.03 for dt in trajectory.time_parameterization_function]

        #start logger node
        self.start_logger(trajectory)

        #initialize action goal
        goal = FollowTrajectory.Goal()
        goal.trajectory = trajectory 

        #send goal and pass callbacks 
        self._trajectory_client.wait_for_server()
        send_goal_future = self._trajectory_client.send_goal_async(goal, feedback_callback=self.trajectory_feedback_callback)
        send_goal_future.add_done_callback(self.trajectory_response_callback)
        pass

    # sees whether action server accepted or rejected trajectory 
    def trajectory_response_callback(self, future):
        goal_handle = future.result()

        # log result 
        if(not goal_handle.accepted):
            self.get_logger().warning("Trajectory Not Accepted..")
            return 
        self.get_logger().info("Starting Trajectory Execution...")

        # start action and call function on completion
        result_future = goal_handle.get_result_async()
        result_future.add_done_callback(self.trajectory_result_callback)
        pass

    # done callback
    def trajectory_result_callback(self, future):
        wrapped_result = future.result()
        result = wrapped_result.result

        # log result
        if(wrapped_result.status == 4 and result.success):
            self.get_logger().info("Trajectory Completed Successfully")

        else:
            self.get_logger().info("Trajectory Quit")

        # set active flag back to false
        self.trajectory_active = False
        pass

    #not currently doing anything with feedback data
    def trajectory_feedback_callback(self, feedback_msg):
        pass



    #helper function that converts angles to end-effector position
    def get_end_coordinates(self, angles):
        frames = np.reshape(forward_kinematics(np.array(angles), self.parameters), (6,4,4))
        return (frames[5][:3,3].astype(float)).tolist()

    #helper function that generates nice random angles within robot specs
    def random_angles(self):
        angles = [
            #phi on [base_min, base_max]
            rng.uniform(self.parameters["base_joint_min"], self.parameters["base_joint_max"]),

            #theta1 on [0, shoulder_max]
            rng.uniform(0., self.parameters["shoulder_joint_max"]),

            #theta2 on [elbow_min, 0]
            rng.uniform(self.parameters["elbow_joint_min"], 0.)
        ]
        return np.degrees(angles)


    # handles keyboard input
    def handle_key(self, key):

        # run test trajectories 
        if(key == ord('t')):
            self.tests_left += self.num_tests
            if(self.tests_left > self.max_tests):
                self.tests_left = self.max_tests
            self.testing_active = True

        # put robot in elbow down configuration 
        elif(key == ord('e')):
            self.elbow_down_init()

        # change number of test trajectories 
        elif(key == ord(']')):
            if(self.num_tests < self.max_increment):
                self.num_tests += 1
        elif(key == ord('[')):
            if(self.num_tests > 1):
                self.num_tests -= 1

        # homing and calibration
        elif((not self.testing_active) and key == ord('c')):
            self.calibrate()
        elif((not self.testing_active) and key == ord('h')):
            self.home()

        return True

    # draws terminal GUI
    def draw(self, stdscr):
        stdscr.clear()

        #trajectory testing data
        stdscr.addstr(0, 0, "======== Linear Trajectory Test ========")
        stdscr.addstr(1, 0, f"Test Increment:   {self.num_tests}")
        stdscr.addstr(2, 0, f"Active Testing:   {self.testing_active}")
        stdscr.addstr(3, 0, f"Tests Left:       {self.tests_left}")
        stdscr.addstr(4, 0, f"Stable:           {self.stable}")

        #statistics display
        if("joint_space" in self.last_trajectory_stats and "cartesian_space" in self.last_trajectory_stats):
            #get relevant stats 
            joint_vec_mae = self.last_trajectory_stats["joint_space"]["vector_stats"]["mae"]
            joint_vec_mean = self.last_trajectory_stats["joint_space"]["vector_stats"]["mean"]
            joint_vec_pct95 = self.last_trajectory_stats["joint_space"]["vector_stats"]["pct95"]
            cart_norm_mae = self.last_trajectory_stats["cartesian_space"]["norm_stats"]["mae"]
            cart_norm_pct95 = self.last_trajectory_stats["cartesian_space"]["norm_stats"]["pct95"]

            stdscr.addstr(6, 0, f"JOINT mae:      {joint_vec_mae[0]:7.2f}, {joint_vec_mae[1]:7.2f}, {joint_vec_mae[2]:7.2f}")
            stdscr.addstr(7, 0, f"JOINT mean:     {joint_vec_mean[0]:7.2f}, {joint_vec_mean[1]:7.2f}, {joint_vec_mean[2]:7.2f}")
            stdscr.addstr(8, 0, f"JOINT 95pct:    {joint_vec_pct95[0]:7.2f}, {joint_vec_pct95[1]:7.2f}, {joint_vec_pct95[2]:7.2f}")
            stdscr.addstr(9, 0, f"CART mae:       {1000*cart_norm_mae:7.4f}")
            stdscr.addstr(10, 0, f"CART 95pct:     {1000*cart_norm_pct95:7.4f}")
            pass

        #joint angle logging
        stdscr.addstr(11, 0, f"ANGLES: {self.current_angles[0]:7.2f}, {self.current_angles[1]:7.2f}, {self.current_angles[2]:7.2f}")

        stdscr.refresh()
        pass

    # looped function that handles keyboard input data and draws GUI
    def run(self, stdscr):
        curses.curs_set(0)
        curses.noecho()
        curses.cbreak()
        stdscr.nodelay(True)
        stdscr.keypad(True)
        while(rclpy.ok()):
            rclpy.spin_once(self, timeout_sec=0.001)
            key = stdscr.getch()
            if(key != -1):
                if(not self.handle_key(key)): break
            self.draw(stdscr)
            time.sleep(0.05)
        pass

pass



def main():
    rclpy.init()
    node = LinearTrajectoryTest()
    curses.wrapper(node.run)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()
