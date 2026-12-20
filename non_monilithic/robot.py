import pycozmo

from constants import ON_WHEEL_OR, VALID_STATUS_OF_ORIENTATION


class robot_class:
    def __init__ (self, client: pycozmo.client.Client = None, expression: str = "procedural",face_is_clear: bool = True, is_moving: bool = False,
                    is_up: bool = False, is_falling: bool = False, fall_intensity: float = 0.0,
                    fall_duration: int = 0, battery_voltage: float = 0.0, 
                    is_poked: bool = False, is_button_pressed: bool = False, is_on_charge: bool = False, 
                    is_on_a_cliff: bool = False, orientation: int = ON_WHEEL_OR, angle: int = 0):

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
        self.angle = angle
        self.accel_x = 0
        self.accel_y = 0

    def __repr__(self):
        return f"expr {self.expression}, \nface_clear {self.face_is_clear}, \nmovin {self.is_moving}, \nis_up {self.is_up}, \nfallin {self.is_falling}, \nfall_for {self.fall_intensity}, \nbattery {self.battery_voltage}, \npoked {self.is_poked}, \nbttn {self.is_button_pressed}, \ncharge {self.is_on_charge}, \ncliff {self.is_on_a_cliff}, \nor {self.orientation}, \nangle {self.angle}, \naccel x & y {self.accel_x} {self.accel_y}"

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
