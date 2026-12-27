import re

deb = False

WAKE_WORD = "cosmo"        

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