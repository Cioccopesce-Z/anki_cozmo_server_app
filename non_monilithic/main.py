import pycozmo
import time
import cv2
import numpy as np

import camera
import handlers
import movement
from robot import robot_class

from handlers import (
    on_robot_state,
    on_robot_poked,
    on_robot_falling_started,
    on_robot_falling_stopped,
    on_button_pressed,
    on_robot_picked_up,
    on_robot_charging,
    on_cliff_detected,
    on_robot_wheels_moving,
    on_robot_orientation_change,
    on_new_image_form_camera
)


def test_cam():

    #testing camera through streaming
    cli.enable_camera(True,True)
    time.sleep(1)

    while True:
        if camera.LATEST_IMAGE_SEEN is not None:

            cli.display_image(camera.make_an_image_displayable(camera.LATEST_IMAGE_SEEN))
            jhonny.face_is_clear = False
            jhonny.expression = "camera"

            cv2.imshow("Robot", cv2.cvtColor(np.array(camera.LATEST_IMAGE_SEEN), cv2.COLOR_RGB2BGR))

        if cv2.waitKey(70) == ord('q'):
            cli.enable_camera(False)
            break
    
    cv2.destroyAllWindows()
    jhonny.restore_procedural_face()

with pycozmo.connect() as cli:

    time.sleep(1)
    
    #since the handler depends on jhonnys name the copy of the object in jhonny should always be before the
    #set of the handler itself
    jhonny = robot_class(cli)
    handlers.jhonny = jhonny
    movement.jhonny = jhonny


    #i think at a handler as running on a different thread and as an "interrupt" that does not interrupt anything
    jhonny.jhonny_cli.add_handler(pycozmo.protocol_encoder.RobotState, on_robot_state)
    jhonny.jhonny_cli.add_handler(pycozmo.protocol_encoder.RobotPoked, on_robot_poked)
    jhonny.jhonny_cli.add_handler(pycozmo.protocol_encoder.FallingStarted, on_robot_falling_started)
    jhonny.jhonny_cli.add_handler(pycozmo.protocol_encoder.FallingStopped, on_robot_falling_stopped)
    jhonny.jhonny_cli.add_handler(pycozmo.protocol_encoder.ButtonPressed, on_button_pressed)
    jhonny.jhonny_cli.add_handler(pycozmo.event.EvtRobotPickedUpChange, on_robot_picked_up)
    jhonny.jhonny_cli.add_handler(pycozmo.event.EvtRobotChargingChange, on_robot_charging)
    jhonny.jhonny_cli.add_handler(pycozmo.event.EvtCliffDetectedChange, on_cliff_detected)
    jhonny.jhonny_cli.add_handler(pycozmo.event.EvtRobotWheelsMovingChange, on_robot_wheels_moving)
    jhonny.jhonny_cli.add_handler(pycozmo.event.EvtRobotOrientationChange, on_robot_orientation_change)
    jhonny.jhonny_cli.add_handler(pycozmo.event.EvtNewRawCameraImage, on_new_image_form_camera)

    jhonny.jhonny_cli.set_head_angle(pycozmo.MAX_HEAD_ANGLE.radians*4 / 6)
    
    

    #test_cam()
    
    #movement.go_to_location(to_x= 100.0, to_y=50.0)
    movement.move_x_unit(3)
    #movement.rotate(45)

    while True:
        time.sleep(1)
        #print("-------------------------")
        #print(jhonny)
