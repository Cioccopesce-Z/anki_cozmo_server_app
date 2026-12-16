import time
import pycozmo
from PIL import Image
import numpy as np

robot_is_picked_up = False #self esplecative
is_clear = True #is clear if the animation face is on procedural face exprression and not on a specific expression
robot_layng_on = "-" #indicate on which side the robot is laying
moving = False #indicate wheter or not the robot wheel are spinning

SIDE_ACCEL = 4000       # mm/s^2 (~0.7 g): above this on accel_y the robot is lying on a side
BACK_WHEEL_SPEED = 120   # mm/s, wheels spin BACKWARDS while the lift goes down (only on the back)


def clear_face():
    global is_clear

    if not is_clear:
        cli.clear_screen()
        is_clear = True

def on_robot_picked_up(cli, state):
    global robot_is_picked_up

    robot_is_picked_up = bool(state)


def on_robot_wheels_moving(cli, state):
    global moving

    moving = bool(state)


#handler for which side he his laying on
def on_robot_state(conn, pos):
    global robot_layng_on

    if pos.pose_pitch_rad > 1.0:
        robot_layng_on = "B"
    elif pos.pose_pitch_rad < -1.0:
        robot_layng_on = "F"
    elif pos.accel_y > SIDE_ACCEL:       # left/right may be swapped, it doesn't matter: both do nothing
        robot_layng_on = "LS"
    elif pos.accel_y < -SIDE_ACCEL:
        robot_layng_on = "RS"
    else:
        robot_layng_on = "-"


def kick_still_needed(mode):
    if mode == "back":
        return robot_layng_on == "B"
    return robot_is_picked_up and robot_layng_on == "-"


def kick(mode):
    min_height = pycozmo.MIN_LIFT_HEIGHT.mm
    max_height = pycozmo.MAX_LIFT_HEIGHT.mm
    mid_height = (min_height + max_height) / 2

    for i in range(8):
        if not kick_still_needed(mode):
            break

        cli.set_lift_height(mid_height, accel=100, max_speed=100)
        time.sleep(0.15)

        # lift going down: on his back, spin the wheels backwards so he drops onto them
        if mode == "back":
            cli.drive_wheels(lwheel_speed=BACK_WHEEL_SPEED, rwheel_speed=BACK_WHEEL_SPEED)

        cli.set_lift_height(min_height, accel=100, max_speed=100)
        time.sleep(0.15)

        if mode == "back":
            cli.drive_wheels(lwheel_speed=-BACK_WHEEL_SPEED, rwheel_speed=-BACK_WHEEL_SPEED)
    cli.drive_wheels(lwheel_speed=0.0, rwheel_speed=0.0)


#this function should execute the conseguence of the global variable about the robot state
def show_emotions_in_case():
    global is_clear

    # on his back (even if the firmware also says "picked up"): normal face, kick, wheels back
    if robot_layng_on == "B":
        clear_face()
        kick("back")

    # held in the air and NOT lying on any side: furious + kick
    elif robot_is_picked_up and robot_layng_on == "-":
        if is_clear:  # draw the face only once, when the state changes
            face = pycozmo.expressions.Fury()
            im = face.render()

            np_im = np.array(im)
            im2 = Image.fromarray(np_im[::2])

            cli.display_image(im2)
            is_clear = False

        kick("air")

    # LS / RS / F, or simply sitting on his wheels: do nothing, normal face
    else:
        clear_face()


with pycozmo.connect() as cli:

    cli.set_volume(65535)

    cli.play_audio("hello.wav")
    cli.wait_for(pycozmo.event.EvtAudioCompleted)

    cli.set_head_angle(pycozmo.MAX_HEAD_ANGLE.radians / 2)

    cli.add_handler(pycozmo.event.EvtRobotPickedUpChange, on_robot_picked_up)
    cli.add_handler(pycozmo.event.EvtRobotWheelsMovingChange, on_robot_wheels_moving)
    cli.add_handler(pycozmo.protocol_encoder.RobotState, on_robot_state)

    while True:
        show_emotions_in_case()
        time.sleep(0.10)
        print(f"robot is on: {robot_layng_on}, and robot is moving: {moving}, is picked up: {robot_is_picked_up}")