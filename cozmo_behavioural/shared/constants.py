import re
import pycozmo

deb = False

WAKE_WORD = "cosmo"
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