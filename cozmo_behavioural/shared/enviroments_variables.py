import pycozmo
import time
from shared.constants import ON_WHEEL_OR, VALID_STATUS_OF_ORIENTATION


def yes_no(value):
    return "yes" if value else "no"

class enviroment_and_self:
    def __init__(self):

        #a brief sum of the robot state as variables setted by the handler
        # i know its not necessary since it is keeped in both the library cli.xx method or variable
        self.cli = None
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
        self.someone_is_talking: bool = False
        self.someone_talking_and_transcribed: bool = False
        self.LAST_AUDIO_LISTENED = None
        self.LAST_AUDIO_TRANSCRIBED_TEXT: str = ""
        self.wake_word_prounaunced: bool = False
        self.asks_to_stop_listen: bool = False
        self.look_x: float = 0.0
        self.look_y: float = 0.0
        self.id_cubes_found: list = []
        self.number_of_cubes_found: int = 0
        self.cube_accel: dict = {}
        self.cube_taps: dict = {}
        self.cube_moving: dict = {}
        self.cube_up_axis: dict = {}

    #claude has done the pesants work
    def __str__(self) -> str:
        orientations = ["on wheels", "on its back", "face down",
                        "on left side", "on right side"]
        image = "none" if self.LATEST_IMAGE_SEEN is None else "{}x{}".format(*self.LATEST_IMAGE_SEEN.size)
        audio = "none" if self.LAST_AUDIO_LISTENED is None else f"{len(self.LAST_AUDIO_LISTENED) / 16000:.1f} s"

        lines = [
            "===== COZMO STATE =====",
            f"BODY     battery: {self.battery_voltage:.2f} V | on charge: {yes_no(self.is_on_charge)} | orientation: {orientations[self.orientation]}",
            f"         accel x: {self.accel_x} y: {self.accel_y} | moving: {yes_no(self.is_moving)} | picked up: {yes_no(self.is_up)} | on a cliff: {yes_no(self.is_on_a_cliff)}",
            f"         falling: {yes_no(self.is_falling)} | last fall: {self.fall_intensity:.1f}, {self.fall_duration} ms | poked: {yes_no(self.is_poked)} | button: {yes_no(self.is_button_pressed)}",
            f"FACE     expression: {self.expression} | screen clear: {yes_no(self.face_is_clear)}",
            f"SIGHT    look x: {self.look_x:+.1f} y: {self.look_y:+.1f} | follow: {yes_no(self.ENABLE_FOLLOW)} | last image: {image}",
            f"HEARING  talking: {yes_no(self.someone_is_talking)} | transcribed: {yes_no(self.someone_talking_and_transcribed)} | wake word: {yes_no(self.wake_word_prounaunced)} | asks to stop: {yes_no(self.asks_to_stop_listen)}",
            f"         last audio: {audio} | last text: {self.LAST_AUDIO_TRANSCRIBED_TEXT!r}",
            f"CUBES    found: {self.number_of_cubes_found} | ids: {self.id_cubes_found}",
        ]

        # one row for every cube that sent at least one event
        cube_ids = set(self.cube_accel) | set(self.cube_taps) | set(self.cube_moving) | set(self.cube_up_axis)

        for cube in sorted(cube_ids):
            accel = "x={} y={} z={}".format(*self.cube_accel[cube]) if cube in self.cube_accel else "unknown"
            moving = yes_no(self.cube_moving[cube]) if cube in self.cube_moving else "unknown"
            lines.append(f"  cube {cube}  accel: {accel} | moving: {moving} | taps: {self.cube_taps.get(cube, 0)} | up axis: {self.cube_up_axis.get(cube, 'unknown')}")

        return "\n".join(lines)

# jhonny as the name of my trusted drug dealer is the robot client
# this comment come from another test module where the cli was called indeed jhonny, im still attached to it
enviroment_state = enviroment_and_self()


#d eprecated, i changed my mind, changing format is a waste and annoying
ENVIROMENT_DICT: dict = {}


def update_enviroment_dict() -> dict:
    """call before reading the dictionary"""
    ENVIROMENT_DICT.update(vars(enviroment_state))
    ENVIROMENT_DICT["updated_at"] = time.time()
    return ENVIROMENT_DICT