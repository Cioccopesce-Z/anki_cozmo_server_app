from threading import Timer
import time
import pycozmo

from shared.constants import (
    deb,
    ON_WHEEL_OR, ON_BACK_OR, ON_FRONT_OR, ON_HIS_LEFT_OR, ON_HIS_RIGHT_OR,
    CAMERA_CENTER_X, CAMERA_CENTER_Y, MAX_OFFSET_X, MAX_OFFSET_Y, SMOOTHING,
    COLORS
)

from shared.enviroments_variables import enviroment_state


 
#handler
def on_cube_event(cli, packet):
    event_name = type(packet).__name__
    cube_number = packet.object_id

    if deb: print(event_name, cube_number)

    if event_name == "ObjectAccel":
        enviroment_state.cube_accel[cube_number] = (
            packet.accel_x,
            packet.accel_y,
            packet.accel_z,
        )

    elif event_name == "ObjectTapped":   # count te taps 
                                        # so u can see the changes maybe? not necessary bu i feel like
                                        #it can get usefull in some game or for some personalisation
        old_taps = enviroment_state.cube_taps.get(cube_number, 0)
        enviroment_state.cube_taps[cube_number] = old_taps + packet.num_taps

    elif event_name == "ObjectMoved":
        enviroment_state.cube_moving[cube_number] = True

    elif event_name == "ObjectStoppedMoving":
        enviroment_state.cube_moving[cube_number] = False

    elif event_name == "ObjectUpAxisChanged":  #it also gives the name, idk who is keeping this old ass robot alive
        enviroment_state.cube_up_axis[cube_number] = packet.axis.name


def on_robot_state(conn: pycozmo.conn.Connection, pkt: pycozmo.protocol_encoder.RobotState) -> None:
    if (deb):
        print("Battery level: {:.01f} V".format(pkt.battery_voltage))
    enviroment_state.accel_x = int(pkt.accel_x)
    enviroment_state.accel_y = int(pkt.accel_y)
    enviroment_state.battery_voltage = pkt.battery_voltage

def on_robot_poked(conn: pycozmo.conn.Connection, pkt: pycozmo.protocol_encoder.RobotPoked) -> None:
    if (deb):
        print("Robot poked.")
    enviroment_state.is_poked = True
    Timer(0.5, setattr, args=(enviroment_state, "is_poked", False)).start()


def on_robot_falling_started(conn: pycozmo.conn.Connection, pkt: pycozmo.protocol_encoder.FallingStarted) -> None:
    if (deb):
        print("Started falling.")
    enviroment_state.is_falling = True


def on_robot_falling_stopped(conn: pycozmo.conn.Connection, pkt: pycozmo.protocol_encoder.FallingStopped) -> None:
    if (deb):
        print("Falling stopped after {} ms. Impact intensity {:.01f}.".format(pkt.duration_ms, pkt.impact_intensity))
    enviroment_state.is_falling = False
    enviroment_state.fall_intensity = pkt.impact_intensity
    enviroment_state.fall_duration = pkt.duration_ms


def on_button_pressed(conn: pycozmo.conn.Connection, pkt: pycozmo.protocol_encoder.ButtonPressed) -> None:
    if pkt.pressed:
        if (deb):
            print("Button pressed.")
        enviroment_state.is_button_pressed = True
    else:
        if (deb):
            print("Button released.")
        enviroment_state.is_button_pressed = False


def on_robot_picked_up(cli: pycozmo.Client, state: bool) -> None:
    #i wouldnt trust this information, the robot has one of the shittiest sensor ive ever seen
    #may i suggest to check also if the robot has done any accleration in the immediate past
    if state:
        if (deb):
            print("Picked up.")
        enviroment_state.is_up = True
    else:
        if (deb):
            print("Put down.")
        enviroment_state.is_up = False


def on_robot_charging(cli: pycozmo.Client, state: bool) -> None:
    if state:
        if (deb):
            print("Started charging.")
        enviroment_state.is_on_charge = True
    else:
        if (deb):
            print("Stopped charging.")
        enviroment_state.is_on_charge = False


def on_cliff_detected(cli: pycozmo.Client, state: bool) -> None:
    if state:
        if (deb):
            print("Cliff detected.")
        enviroment_state.is_on_a_cliff = True
    else:
        enviroment_state.is_on_a_cliff = False


def on_robot_wheels_moving(cli: pycozmo.Client, state: bool) -> None:
    if state:
        if (deb):
            print("Started moving.")
        enviroment_state.is_moving = True
    else:
        if (deb):
            print("Stopped moving.")
        enviroment_state.is_moving = False


def on_robot_orientation_change(cli: pycozmo.Client, orientation: pycozmo.robot.RobotOrientation) -> None:
    if orientation == pycozmo.robot.RobotOrientation.ON_THREADS:
        if (deb):
            print("On threads.")
        enviroment_state.orientation = ON_WHEEL_OR
    elif orientation == pycozmo.robot.RobotOrientation.ON_BACK:
        if (deb):
            print("On back.")
        enviroment_state.orientation = ON_BACK_OR
    elif orientation == pycozmo.robot.RobotOrientation.ON_FACE:
        if (deb):
            print("On front.")
        enviroment_state.orientation = ON_FRONT_OR
    elif orientation == pycozmo.robot.RobotOrientation.ON_LEFT_SIDE:
        if (deb):
            print("On left side.")
        enviroment_state.orientation = ON_HIS_LEFT_OR
    elif orientation == pycozmo.robot.RobotOrientation.ON_RIGHT_SIDE:
        if (deb):
            print("On right side.")
        enviroment_state.orientation = ON_HIS_RIGHT_OR


def on_new_image_form_camera(cli, image):
    enviroment_state.LATEST_IMAGE_SEEN = image

def on_motion(cli, motion):
    x, y = motion.centroid
    target_x = (CAMERA_CENTER_X - x) / CAMERA_CENTER_X * MAX_OFFSET_X
    target_y = (y - CAMERA_CENTER_Y) / CAMERA_CENTER_Y * MAX_OFFSET_Y

    enviroment_state.look_x += (target_x - enviroment_state.look_x) * SMOOTHING
    enviroment_state.look_y += (target_y - enviroment_state.look_y) * SMOOTHING