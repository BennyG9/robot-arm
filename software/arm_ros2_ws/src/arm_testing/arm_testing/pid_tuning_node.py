import rclpy
from rclpy.node import Node

from arm_interfaces.srv import SetPID

import time
import copy
import curses


class PIDTuner(Node):

    def __init__(self):
        super().__init__("pid_tuning_node")

        #set PID service client
        self.pid_client = self.create_client(SetPID, "set_pid")

        #gains that were last sent to the STM32, initialized to STM32 init gains 
        self.current_gains = {
            "base": {
                "id": 0,
                "Kp": 3.5,
                "Ki": 0.0,
                "Kd": 0.0
            },
            "shoulder": {
                "id": 1,
                "Kp": 1.0,
                "Ki": 0.0,
                "Kd": 0.0
            },
            "elbow": {
                "id": 2,
                "Kp": 3.5,
                "Ki": 0.0,
                "Kd": 0.0
            }
        }

        #gains user can send to STM32
        self.next_gains = copy.deepcopy(self.current_gains)

        #state variables 
        self.selected_joint = None
        self.gain_increment = 0.1

        self.get_logger().info("PID Tuning Node Initiated")
        pass


    #send all new PID gains to STM32 bridge node
    def send_gains(self):
        #send gains
        for joint_name, values in self.next_gains.items():
            request = SetPID.Request()

            request.joint_id = values["id"]
            request.kp = values["Kp"]
            request.ki = values["Ki"]
            request.kd = values["Kd"]

            self.pid_client.call_async(request)
            pass

        #save sent gains 
        self.current_gains = copy.deepcopy(self.next_gains)
        pass


    # handles keyboard input
    def handle_key(self, key):

        #quit
        if(key == ord('q')):
            self.get_logger().info("Closing PID Tuning Node")
            return False

        #joint select
        elif(key == ord('1')):
            self.selected_joint = "base"
        elif(key == ord('2')):
            self.selected_joint = "shoulder"
        elif(key == ord('3')):
            self.selected_joint = "elbow"

        #gain unit increment, bounded by 0 and 1
        elif(key == ord('[')):
            self.gain_increment -= 0.01
            if(self.gain_increment < 0.01): self.gain_increment = 0.01
        elif(key == ord(']')):
            self.gain_increment += 0.01
            if(self.gain_increment > 1): self.gain_increment = 1.0 

        #increment gain
        elif(key == ord('i')):
            self.next_gains[self.selected_joint]["Kp"] += self.gain_increment
        elif(key == ord('j')):
            self.next_gains[self.selected_joint]["Kp"] -= self.gain_increment
        elif(key == ord('o')):
            self.next_gains[self.selected_joint]["Ki"] += self.gain_increment
        elif(key == ord('k')):
            self.next_gains[self.selected_joint]["Ki"] -= self.gain_increment
        elif(key == ord('p')):
            self.next_gains[self.selected_joint]["Kd"] += self.gain_increment
        elif(key == ord('l')):
            self.next_gains[self.selected_joint]["Kd"] -= self.gain_increment

        #publish new gains
        elif(key == ord('s')):
            self.send_gains()

        return True


    # draws terminal GUI
    def draw(self, stdscr):
        stdscr.clear()

        stdscr.addstr(0, 0, "======== PID Tuning ========")

        line = 1
        for name, values in self.next_gains.items():
            name_str = ("[" + name + "]") if(self.selected_joint == name) else name
            stdscr.addstr(line, 0, f"{name_str}: {values['Kp']:7.2f}, {values['Ki']:7.2f}, {values['Kd']:7.2f}")
            line += 1
            pass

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
    node = PIDTuner()
    curses.wrapper(node.run)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()
