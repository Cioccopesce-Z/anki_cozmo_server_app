
import pycozmo
import time
from PIL import Image
import cv2
import numpy as np
import math

deb = False

FORWARD           =  0
BACKWORD          =  1
ROTATE            =  10
QUARTER_TURN_SX   =  0
QUARTER_TURN_DX   =  1

VALID_STATUS_OF_POINTING_ROTATION = {FORWARD, BACKWORD, QUARTER_TURN_DX, QUARTER_TURN_SX}

ON_WHEEL_OR          =  0
ON_BACK_OR           =  1
ON_FRONT_OR          =  2
ON_HIS_LEFT_OR       =  3
ON_HIS_RIGHT_OR      =  4

VALID_STATUS_OF_ORIENTATION = {ON_WHEEL_OR, ON_BACK_OR, ON_FRONT_OR, ON_HIS_LEFT_OR, ON_HIS_RIGHT_OR}


BASE_WHEEL_SPEED     =  80 #speed is in mm/s
BASE_WHEEL_ACCEL = 100.0 # mm/s2
UNIT = 100 #1 unit is 10 cm or 100mm

LATEST_IMAGE_SEEN = None

expressions = [
        pycozmo.expressions.Anger(),
        pycozmo.expressions.Sadness(),
        pycozmo.expressions.Happiness(),
        pycozmo.expressions.Surprise(),
        pycozmo.expressions.Disgust(),
        pycozmo.expressions.Fear(),
        pycozmo.expressions.Pleading(),
        pycozmo.expressions.Vulnerability(),
        pycozmo.expressions.Despair(),
        pycozmo.expressions.Guilt(),
        pycozmo.expressions.Disappointment(),
        pycozmo.expressions.Embarrassment(),
        pycozmo.expressions.Horror(),
        pycozmo.expressions.Skepticism(),
        pycozmo.expressions.Annoyance(),
        pycozmo.expressions.Fury(),
        pycozmo.expressions.Suspicion(),
        pycozmo.expressions.Rejection(),
        pycozmo.expressions.Boredom(),
        pycozmo.expressions.Tiredness(),
        pycozmo.expressions.Asleep(),
        pycozmo.expressions.Confusion(),
        pycozmo.expressions.Amazement(),
        pycozmo.expressions.Excitement(),
    ]

class robot_class:
    def __init__ (self, client: pycozmo.client.Client = None, expression: str = "procedural",face_is_clear: bool = True, is_moving: bool = False,
                    is_up: bool = False, is_falling: bool = False, fall_intensity: float = 0.0,
                    fall_duration: int = 0, battery_voltage: float = 0.0, 
                    is_poked: bool = False, is_button_pressed: bool = False, is_on_charge: bool = False, 
                    is_on_a_cliff: bool = False, orientation: int = ON_WHEEL_OR, direction: int = FORWARD):

        #a brief sum of the robot state as variables setted by the handler
        self.jhonny_cli = client
        self.expression = expression
        self.face_is_clear = face_is_clear
        self.is_moving = is_moving
        self.is_up = is_up
        self.is_falling = is_falling
        self.fall_intensity = fall_intensity
        self.fall_duration = fall_duration
        self.battery_voltage = battery_voltage
        self.is_poked = is_poked
        self.is_button_pressed = is_button_pressed
        self.is_on_charge = is_on_charge
        self.is_on_a_cliff = is_on_a_cliff
        self.orientation = orientation
        self.direction_pointing_to = direction #keep track of the rotation 

    def __repr__(self):
        return f"expr {self.expression}, \nface_clear {self.face_is_clear}, \nmovin {self.is_moving}, \nis_up {self.is_up}, \nfallin {self.is_falling}, \nfall_for {self.fall_intensity}, \nbattery {self.battery_voltage}, \npoked {self.is_poked}, \nbttn {self.is_button_pressed}, \ncharge {self.is_on_charge}, \ncliff {self.is_on_a_cliff}, \nor {self.orientation}"

    #bult-in to check if may the orientation is changed manually and not by the handler but by an idiot
    def change_orientation(self, orientation: int):
        if orientation not in VALID_STATUS_OF_ORIENTATION:
            print(
                f"The robot direction cannot be changed to {orientation} "
                f"since the new orientation isn't valid. "
                f"Keeping the previous one: {self.orientation}"
            )
        else:
            self.orientation = orientation

    min_height = pycozmo.MIN_LIFT_HEIGHT.mm
    max_height = pycozmo.MAX_LIFT_HEIGHT.mm
    mid_height = (min_height + max_height) / 2

    #wrapper function for operating the robot (same concept as upperquoted )
    #nevermind im tired, just use the client function in pycozmo
    def restore_procedural_face(self):
        if not self.face_is_clear:
            #the robot object is in the self passed object ( type(self) = robot_class)
            self.jhonny_cli.clear_screen()
            self.expression = "procedural"
            self.face_is_clear = True


#jhonny as the name of my trusted drug dealer is the robot client


#handler
def on_robot_state(conn: pycozmo.conn.Connection, pkt: pycozmo.protocol_encoder.RobotState) -> None:
    if (deb):print("Battery level: {:.01f} V".format(pkt.battery_voltage))
    jhonny.battery_voltage = pkt.battery_voltage


def on_robot_poked(conn: pycozmo.conn.Connection, pkt: pycozmo.protocol_encoder.RobotPoked) -> None:
    if (deb):print("Robot poked.")
    #REMEMBER to set it false once jhonny has done what he has to do with this information !!!!!!!!!
    jhonny.is_poked = True
    time.sleep(0.5)
    jhonny.is_poked = False


def on_robot_falling_started(conn: pycozmo.conn.Connection, pkt: pycozmo.protocol_encoder.FallingStarted) -> None:
    if (deb):print("Started falling.")
    jhonny.is_falling = True


def on_robot_falling_stopped(conn: pycozmo.conn.Connection, pkt: pycozmo.protocol_encoder.FallingStopped) -> None:
    if (deb):print("Falling stopped after {} ms. Impact intensity {:.01f}.".format(pkt.duration_ms, pkt.impact_intensity))
    jhonny.is_falling = False
    jhonny.fall_intensity = pkt.impact_intensity
    jhonny.fall_duration = pkt.duration_ms

def on_button_pressed(conn: pycozmo.conn.Connection, pkt: pycozmo.protocol_encoder.ButtonPressed) -> None:
    if pkt.pressed:
        if (deb):print("Button pressed.")
        jhonny.is_button_pressed = True
    else:
        if (deb):print("Button released.")
        jhonny.is_button_pressed = False


def on_robot_picked_up(cli: pycozmo.Client, state: bool) -> None:
    #i wouldnt trust this information, the robot has one of the shittiest sensor ive ever seen
    #may i suggest to check also if the robot has done any accleration in the immediate past
    if state:
        if (deb):print("Picked up.")
        jhonny.is_up = True
    else:
        if (deb):print("Put down.")
        jhonny.is_up = False


def on_robot_charging(cli: pycozmo.Client, state: bool) -> None:
    if state:
        if (deb):print("Started charging.")
        jhonny.is_on_charge = True
    else:
        if (deb):print("Stopped charging.")
        jhonny.is_on_charge = False


def on_cliff_detected(cli: pycozmo.Client, state: bool) -> None:
    if state:
        if (deb):print("Cliff detected.")
        jhonny.is_on_a_cliff = True
    else:
        jhonny.is_on_a_cliff = False


def on_robot_wheels_moving(cli: pycozmo.Client, state: bool) -> None:
    if state:
        if (deb):print("Started moving.")
        jhonny.is_moving = True
    else:
        if (deb):print("Stopped moving.")
        jhonny.is_moving = False


def on_robot_orientation_change(cli: pycozmo.Client, orientation: pycozmo.robot.RobotOrientation) -> None:
    if orientation == pycozmo.robot.RobotOrientation.ON_THREADS:
        if (deb):print("On threads.")
        jhonny.change_orientation(ON_WHEEL_OR)
    elif orientation == pycozmo.robot.RobotOrientation.ON_BACK:
        if (deb):print("On back.")
        jhonny.change_orientation(ON_BACK_OR)
    elif orientation == pycozmo.robot.RobotOrientation.ON_FACE:
        if (deb):print("On front.")
        jhonny.change_orientation(ON_FRONT_OR)
    elif orientation == pycozmo.robot.RobotOrientation.ON_LEFT_SIDE:
        if (deb):print("On left side.")
        jhonny.change_orientation(ON_HIS_LEFT_OR)
    elif orientation == pycozmo.robot.RobotOrientation.ON_RIGHT_SIDE:
        if (deb): print("On right side.")
        jhonny.change_orientation(ON_HIS_RIGHT_OR)


#camera function------------------------------------------------------

#camera definitions are: 14fps 320*240
#tobot can display 128*32

def make_an_image_displayable(im):
    im = im.resize((68, 17))
    # Convert to binary image.
    im = im.convert('1')
    # Mirror the image.
    im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    # Construct a 128x32 image that the robot can display.
    im2 = Image.new("1", (128, 32))
    im2.paste(im, (30, 7))
    return im2

def on_new_image_form_camera(cli,image):

    global LATEST_IMAGE_SEEN
    LATEST_IMAGE_SEEN = image




#mapping and moving function --------------------------------------------
SX_FREE   = 0
DX_FREE   = 1
BOTH_FREE = 2

def check_if_side_free(side: int):
    pass

#check whether or not  
def interrupt_moving_if_wall():
    pass

#return true or false if the roation was sucsefull
#if not he rotate back in his original direction
def rotate(direction_to_point_to: int) -> bool:

    if direction_to_point_to not in VALID_STATUS_OF_POINTING_ROTATION:
        print(f"cannot accept this direction to rotate to {direction_to_point_to}")
        return False

    else:
        pass


CALIBRATION = 1.06

def move_x_unit(x: float):
    distance = abs(x) * UNIT
    v = BASE_WHEEL_SPEED
    a = BASE_WHEEL_ACCEL
    speed = v if x >= 0 else -v

    ramp_distance = v**2 / (2 * a)
    if distance >= ramp_distance:
        t = distance / v + v / (2 * a)   # ramp + cruise
    else:
        t = math.sqrt(2 * distance / a)  # never reaches full speed

    t *= CALIBRATION

    jhonny.jhonny_cli.drive_wheels(
        speed, speed,
        lwheel_acc=a, rwheel_acc=a,    # make the robot actually use this accel
        duration=t,
    )

GOTO_CALIBRATION = 1.14


def go_to_location(to_x: float, to_y: float) -> bool:

    to_y *= GOTO_CALIBRATION
    print(f"to_y = {to_y}")

    target = pycozmo.util.Pose(to_x, to_y, 0.0, angle_z=pycozmo.util.Angle(degrees=0.0))
    jhonny.jhonny_cli.go_to_pose(target, relative_to_robot=True)




with pycozmo.connect() as cli:

    time.sleep(1)
    
    #since the handler depends on jhonnys name the copy of the object in jhonny should always be before the
    #set of the handler itself
    jhonny = robot_class(cli)


    #i think at a handler as running on a different thread and as an "interrupt" that does not interrupt anything
    jhonny.jhonny_cli.add_handler(pycozmo.protocol_encoder.RobotState, on_robot_state, one_shot= True)
    cli.add_handler(pycozmo.protocol_encoder.RobotPoked, on_robot_poked)
    cli.add_handler(pycozmo.protocol_encoder.FallingStarted, on_robot_falling_started)
    cli.add_handler(pycozmo.protocol_encoder.FallingStopped, on_robot_falling_stopped)
    cli.add_handler(pycozmo.protocol_encoder.ButtonPressed, on_button_pressed)
    cli.add_handler(pycozmo.event.EvtRobotPickedUpChange, on_robot_picked_up)
    cli.add_handler(pycozmo.event.EvtRobotChargingChange, on_robot_charging)
    cli.add_handler(pycozmo.event.EvtCliffDetectedChange, on_cliff_detected)
    cli.add_handler(pycozmo.event.EvtRobotWheelsMovingChange, on_robot_wheels_moving)
    cli.add_handler(pycozmo.event.EvtRobotOrientationChange, on_robot_orientation_change)
    cli.add_handler(pycozmo.event.EvtNewRawCameraImage, on_new_image_form_camera)

    cli.set_head_angle(pycozmo.MAX_HEAD_ANGLE.radians*4 / 6)

    #testing camera through streaming
    cli.enable_camera(True,True)
    time.sleep(1)

    while True:
        if LATEST_IMAGE_SEEN is not None:

            cli.display_image(make_an_image_displayable(LATEST_IMAGE_SEEN))
            jhonny.face_is_clear = False
            jhonny.expression = "camera"

            cv2.imshow("Robot", cv2.cvtColor(np.array(LATEST_IMAGE_SEEN), cv2.COLOR_RGB2BGR))

        if cv2.waitKey(70) == ord('q'):
            cli.enable_camera(False)
            break
    
    cv2.destroyAllWindows()
    jhonny.restore_procedural_face()

    # both goes 5cm upfront
    #move_x_unit(0.5) 
    go_to_location(50.0,30.0)

    while True:
        time.sleep(1)
        print("-------------------------")
        print(jhonny)