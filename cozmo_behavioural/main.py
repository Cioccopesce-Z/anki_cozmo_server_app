import threading
import time

import pycozmo

from enviroment import listening, sensor
from shared.enviroments_variables import enviroment_state
from shared.constants import max_angle_head


def listen_forever():
    while True:
        listening.ecoute()

def stampa_stato():
    while True:
        print(enviroment_state)
        time.sleep(0.75)


with pycozmo.connect() as cli:

    enviroment_state.cli = cli

    cli.set_head_angle(max_angle_head)

    cli.add_handler(pycozmo.event.EvtMotionDetected, sensor.on_motion)
    cli.add_handler(pycozmo.protocol_encoder.RobotState, sensor.on_robot_state)
    cli.add_handler(pycozmo.protocol_encoder.RobotPoked, sensor.on_robot_poked)
    cli.add_handler(pycozmo.protocol_encoder.FallingStarted, sensor.on_robot_falling_started)
    cli.add_handler(pycozmo.protocol_encoder.FallingStopped, sensor.on_robot_falling_stopped)
    cli.add_handler(pycozmo.protocol_encoder.ButtonPressed, sensor.on_button_pressed)
    cli.add_handler(pycozmo.event.EvtRobotPickedUpChange, sensor.on_robot_picked_up)
    cli.add_handler(pycozmo.event.EvtRobotChargingChange, sensor.on_robot_charging)
    cli.add_handler(pycozmo.event.EvtCliffDetectedChange, sensor.on_cliff_detected)
    cli.add_handler(pycozmo.event.EvtRobotWheelsMovingChange, sensor.on_robot_wheels_moving)
    cli.add_handler(pycozmo.event.EvtRobotOrientationChange, sensor.on_robot_orientation_change)
    cli.add_handler(pycozmo.event.EvtNewRawCameraImage, sensor.on_new_image_form_camera)

    cli.vision.enable_motion_detection()
    enviroment_state.ENABLE_FOLLOW = True
    cli.enable_camera(enable=True, color=False)

    threading.Thread(target=listen_forever, daemon=True).start()

    threading.Thread(target=stampa_stato, daemon=True).start()

    print("==================got after listen=================")

    # tiene aperta la connessione finché premi Ctrl+C
    while True:
        time.sleep(1)