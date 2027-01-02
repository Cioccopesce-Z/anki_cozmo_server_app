import threading
import time

import pycozmo

from enviroment import listening, sensor
from shared.enviroments_variables import enviroment_state
from shared.constants import mid_angle_head, max_angle_head, min_angle_head

from emotive.steem_emotion_from_enviroment import update_emotions
from shared.behavioural_variables import emotions
from robot import cubes


def loop_ascolto():
    # può bloccarsi mentre ascolta, senza fermare le emozioni
    while True:
        listening.ecoute()
        time.sleep(0.05)


def loop_emozioni():
    while True:
        update_emotions()
        time.sleep(0.75)   # 4 update in 3 sec


def loop_stampa():
    while True:
        print(enviroment_state) 
        print(emotions)
        time.sleep(0.5)


def activate_follow(cli):
    cli.vision.enable_motion_detection()
    enviroment_state.ENABLE_FOLLOW = True
    cli.enable_camera(enable=True, color=False)


    

def add_handlers(cli):
     
    handlers = [
        (pycozmo.event.EvtMotionDetected, sensor.on_motion),
        (pycozmo.protocol_encoder.RobotState, sensor.on_robot_state),
        (pycozmo.protocol_encoder.RobotPoked, sensor.on_robot_poked),
        (pycozmo.protocol_encoder.FallingStarted, sensor.on_robot_falling_started),
        (pycozmo.protocol_encoder.FallingStopped, sensor.on_robot_falling_stopped),
        (pycozmo.protocol_encoder.ButtonPressed, sensor.on_button_pressed),
        (pycozmo.event.EvtRobotPickedUpChange, sensor.on_robot_picked_up),
        (pycozmo.event.EvtRobotChargingChange, sensor.on_robot_charging),
        (pycozmo.event.EvtCliffDetectedChange, sensor.on_cliff_detected),
        (pycozmo.event.EvtRobotWheelsMovingChange, sensor.on_robot_wheels_moving),
        (pycozmo.event.EvtRobotOrientationChange, sensor.on_robot_orientation_change),
        (pycozmo.event.EvtNewRawCameraImage, sensor.on_new_image_form_camera),
        (pycozmo.protocol_encoder.ObjectUpAxisChanged, sensor.on_cube_event),
        (pycozmo.protocol_encoder.ObjectStoppedMoving, sensor.on_cube_event),
        (pycozmo.protocol_encoder.ObjectMoved, sensor.on_cube_event),
        (pycozmo.protocol_encoder.ObjectTapped, sensor.on_cube_event),
        (pycozmo.protocol_encoder.ObjectAccel, sensor.on_cube_event),
    ]

    for event, function in handlers:
        cli.add_handler(event, function)


with pycozmo.connect() as cli:

    enviroment_state.cli = cli

    cli.set_head_angle(mid_angle_head)

    add_handlers(cli)
    activate_follow(cli)
    cubes.search_and_connect_cube(cli) # i dunno wherelse to put it and i dont like keeping this call here
                                        # i kind of feel like its wrong

    for loop in (loop_ascolto, loop_emozioni, loop_stampa):
        threading.Thread(target=loop, daemon=True).start()

    while True:
        time.sleep(1)