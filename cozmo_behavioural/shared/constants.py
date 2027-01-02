import re
import pycozmo

deb = False

#easier ive tested the module now they are deprecated but used in robot/cubes.py in the identify module
#i hate how if someone will delete this, the change wouldnt have been caught because it check at runtime,
#i suggest, but cause im really proud of it and i have tatooed it, check out my other repo Cioccopesce-Z/fegh
REDL = pycozmo.lights.red_light
GREENL = pycozmo.lights.green_light
BLUEL = pycozmo.lights.blue_light
OFFL = pycozmo.lights.off_light

WAKE_WORD = ("cosmo", "cozmo")
STOP_LISTENING_WORD = re.compile(r"\W*stop\W*")  # solo "stop", anche con punteggiatura

frame_rate = 15  # usato da test_vision/vision.py

CAMERA_CENTER_X = 160.0
CAMERA_CENTER_Y = 120.0
MAX_OFFSET_X = 55.0
MAX_OFFSET_Y = 45.0

SMOOTHING = 0.4  # 1 = nessuno smoothing, più basso = più morbido

ON_WHEEL_OR          =  0
ON_BACK_OR           =  1
ON_FRONT_OR          =  2
ON_HIS_LEFT_OR       =  3
ON_HIS_RIGHT_OR      =  4

COLORS = {
    "red":     (255, 0, 0),
    "green":   (0, 255, 0),
    "blue":    (0, 0, 255),
    "yellow":  (255, 255, 0),
    "cyan":    (0, 255, 255),
    "magenta": (255, 0, 255),
    "orange":  (255, 128, 0),
    "purple":  (128, 0, 255),
    "pink":    (255, 64, 160),
    "white":   (255, 255, 255),
    "a_color": (246, 179, 160),
}


VALID_STATUS_OF_ORIENTATION = {ON_WHEEL_OR, ON_BACK_OR, ON_FRONT_OR, ON_HIS_LEFT_OR, ON_HIS_RIGHT_OR}

#used in movement
BASE_WHEEL_SPEED     =  80 #speed is in mm/s
BASE_WHEEL_ACCEL = 100.0 # mm/s2
UNIT = 100 #1 unit is 10 cm or 100mm

min_height_lift = pycozmo.MIN_LIFT_HEIGHT.mm
max_height_lift = pycozmo.MAX_LIFT_HEIGHT.mm
mid_height_lift = (min_height_lift + max_height_lift) / 2

min_angle_head = pycozmo.MIN_HEAD_ANGLE.radians
max_angle_head = pycozmo.MAX_HEAD_ANGLE.radians
mid_angle_head = (min_angle_head + max_angle_head) / 2