import numpy as np

from kinematics.forward_kinematics import forward_kinematics
from arm_description.validation import validate_angles


def angles_to_path(angles, robot):

    #angles and path init
    angles = np.array(angles)
    path = np.zeros(angles.shape)

    #iterate over each set of angles 
    index = 0
    for q in angles:

        #raise RuntimeError(f"q.shape = {q.shape}")

        #discard angles out of reach
        #valid_angles = validate_angles(q, robot)
        #if(not valid_angles):
        #    path[:, index] = [np.nan, np.nan, np.nan]
        #    index += 1
        #    continue

        #convert angles to cartesian frames and end coordinates
        frames = forward_kinematics(q, robot)
        end_coords = frames[5][:3,3]

        #save coords
        path[index, :] = end_coords[:]

        index +=1 
        pass
    return path









