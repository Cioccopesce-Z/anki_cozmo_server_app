import pycozmo
import time
from constants import ON_WHEEL_OR, VALID_STATUS_OF_ORIENTATION


class enviroment_and_self:
    def __init__(self):

        #a brief sum of the robot state as variables setted by the handler
        self.expression: str = "procedural"
        self.face_is_clear: bool = True
        self.is_moving: bool = False
        self.is_up: bool = False
        self.is_falling: bool = False
        self.fall_intensity: float = 0
        self.fall_duration: int = 0
        self.battery_voltage: float = 0
        self.is_poked: bool = False
        self.is_button_pressed: bool = False
        self.is_on_charge: bool = False
        self.is_on_a_cliff: bool = False
        self.orientation: int = ON_WHEEL_OR
        self.accel_x: float = 0
        self.accel_y: float = 0
        self.LATEST_IMAGE_SEEN = None
        self.ENABLE_FOLLOW: bool = False
        self.someone_talking: bool = False
        self.someone_talking_and_transcribed: bool = False
        self.LAST_AUDIO_LISTENED = None
        self.LAST_AUDIO_TRANSCRIBED_TEXT: str = ""
        self.wake_word_prounaunced: bool = False
        self.asks_to_stop_listen: bool = False
        self.oggetti_tracked: dict = {}

    def __repr__(self):
        return f"expr {self.expression}, \nface_clear {self.face_is_clear}, \nmovin {self.is_moving}, \nis_up {self.is_up}, \nfallin {self.is_falling}, \nfall_for {self.fall_intensity}, \nbattery {self.battery_voltage}, \npoked {self.is_poked}, \nbttn {self.is_button_pressed}, \ncharge {self.is_on_charge}, \ncliff {self.is_on_a_cliff}, \nor {self.orientation}, \naccel x & y {self.accel_x} {self.accel_y}"


#jhonny as the name of my trusted drug dealer is the robot client
enviroment_state = enviroment_and_self()

ENVIROMENT_DICT: dict = {}


def update_enviroment_dict() -> dict:
    """Crea (alla prima chiamata) e aggiorna il dizionario globale."""
    ENVIROMENT_DICT.update(vars(enviroment_state))
    ENVIROMENT_DICT["updated_at"] = time.time()
    return ENVIROMENT_DICT