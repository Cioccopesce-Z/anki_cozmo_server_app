
import pycozmo
import time

FORWARD           =  0
BACKWORD          =  1
ROTATE            =  10
QUARTER_TURN_SX   =  0
QUARTER_TURN_DX   =  1
HALF_TURN_SX      =  2
HALF_TURN_DX      =  3

ON_WHEEL_OR          =  0
ON_BACK_OR           =  1
ON_FRONT_OR          =  2
ON_HIS_LEFT_OR       =  3
ON_HIS_RIGHT_OR      =  4

VALID_STATUS_OF_ORIENTATION = {ON_WHEEL_OR, ON_BACK_OR, ON_FRONT_OR, ON_HIS_LEFT_OR, ON_HIS_RIGHT_OR}
BASE_WHEEL_SPEED     =  10 #speed is in mm/s


class robot_class:
    def __init__ (self,cli: pycozmo.client.Client = None, expression: str = "procedural",face_is_clear: bool = True, is_moving: bool = False,
                    is_up: bool = False, is_falling: bool = False, fall_intensity: float = 0.0,
                    fall_duration: int = 0, battery_voltage: float = 0.0, 
                    is_poked: bool = False, is_button_pressed: bool = False, is_on_charge: bool = False, 
                    is_on_a_cliff: bool = False, orientation: int = ON_WHEEL_OR):

        #a brief sum of the robot state as variables setted by the handler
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
        self.jhonny_cli = cli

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

    def restore_procedural_face():
        if not self.is_clear:
            jhonny_cli.clear_screen()
            self.is_clear = True


#jhonny as the name of my trusted drug dealer is the robot client


#handler
def on_robot_state(conn: pycozmo.conn.Connection, pkt: pycozmo.protocol_encoder.RobotState) -> None:
    print("Battery level: {:.01f} V".format(pkt.battery_voltage))
    jhonny.battery_voltage = pkt.battery_voltage


def on_robot_poked(conn: pycozmo.conn.Connection, pkt: pycozmo.protocol_encoder.RobotPoked) -> None:
    print("Robot poked.")
    #REMEMBER to set it false once jhonny has done what he has to do with this information !!!!!!!!!
    jhonny.is_poked = True


def on_robot_falling_started(conn: pycozmo.conn.Connection, pkt: pycozmo.protocol_encoder.FallingStarted) -> None:
    print("Started falling.")
    jhonny.fall.is_falling = True


def on_robot_falling_stopped(conn: pycozmo.conn.Connection, pkt: pycozmo.protocol_encoder.FallingStopped) -> None:
    print("Falling stopped after {} ms. Impact intensity {:.01f}.".format(pkt.duration_ms, pkt.impact_intensity))
    jhonny.is_falling = False
    jhonny.fall_intensity = pkt.impact_intensity
    jhonny.fall_duration = pkt.duration_ms

def on_button_pressed(conn: pycozmo.conn.Connection, pkt: pycozmo.protocol_encoder.ButtonPressed) -> None:
    if pkt.pressed:
        print("Button pressed.")
        jhonny.is_button_pressed = True
    else:
        print("Button released.")
        jhonny.is_button_pressed = False


def on_robot_picked_up(cli: pycozmo.Client, state: bool) -> None:
    #i wouldnt trust this information, the robot has one of the shittiest sensor ive ever seen
    #may i suggest to check also if the robot has done any accleration in the immediate past
    if state:
        print("Picked up.")
        jhonny.is_up = True
    else:
        print("Put down.")
        jhonny.is_up = False


def on_robot_charging(cli: pycozmo.Client, state: bool) -> None:
    if state:
        print("Started charging.")
        jhonny.is_on_charge = True
    else:
        print("Stopped charging.")
        jhonny.is_on_charge = False


def on_cliff_detected(cli: pycozmo.Client, state: bool) -> None:
    if state:
        print("Cliff detected.")
        jhonny.is_on_a_cliff = True


def on_robot_wheels_moving(cli: pycozmo.Client, state: bool) -> None:
    if state:
        print("Started moving.")
        jhonny.is_moving = True
    else:
        print("Stopped moving.")
        jhonny.is_moving = False


def on_robot_orientation_change(cli: pycozmo.Client, orientation: pycozmo.robot.RobotOrientation) -> None:
    if orientation == pycozmo.robot.RobotOrientation.ON_THREADS:
        print("On threads.")
        jhonny.change_orientation(ON_WHEEL_OR)
    elif orientation == pycozmo.robot.RobotOrientation.ON_BACK:
        print("On back.")
        jhonny.change_orientation(ON_BACK_OR)
    elif orientation == pycozmo.robot.RobotOrientation.ON_FACE:
        print("On front.")
        jhonny.change_orientation(ON_FRONT_OR)
    elif orientation == pycozmo.robot.RobotOrientation.ON_LEFT_SIDE:
        print("On left side.")
        jhonny.change_orientation(ON_HIS_LEFT_OR)
    elif orientation == pycozmo.robot.RobotOrientation.ON_RIGHT_SIDE:
        print("On right side.")
        jhonny.change_orientation(ON_HIS_RIGHT_OR)


with pycozmo.connect() as cli:

    time.sleep(1)
    
    #since the handler depends on jhonnys name the copy of the object in jhonny should always be before the
    #set of the handler itself
    jhonny = robot_class(cli)


    #i think at a handler as running on a different thread and as an "interrupt" that does not interrupt anything
    cli.add_handler(pycozmo.protocol_encoder.RobotState, on_robot_state)
    cli.add_handler(pycozmo.protocol_encoder.RobotPoked, on_robot_poked)
    cli.add_handler(pycozmo.protocol_encoder.FallingStarted, on_robot_falling_started)
    cli.add_handler(pycozmo.protocol_encoder.FallingStopped, on_robot_falling_stopped)
    cli.add_handler(pycozmo.protocol_encoder.ButtonPressed, on_button_pressed)
    cli.add_handler(pycozmo.event.EvtRobotPickedUpChange, on_robot_picked_up)
    cli.add_handler(pycozmo.event.EvtRobotChargingChange, on_robot_charging)
    cli.add_handler(pycozmo.event.EvtCliffDetectedChange, on_cliff_detected)
    cli.add_handler(pycozmo.event.EvtRobotWheelsMovingChange, on_robot_wheels_moving)
    cli.add_handler(pycozmo.event.EvtRobotOrientationChange, on_robot_orientation_change)

    cli.set_head_angle(pycozmo.MAX_HEAD_ANGLE.radians / 2)

    while True:
        time.sleep(1)