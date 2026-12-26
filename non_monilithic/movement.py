import math
import time
import pycozmo

from constants import (
    BASE_WHEEL_SPEED, BASE_WHEEL_ACCEL, UNIT, ON_WHEEL_OR
)
from robot import jhonny


#mapping and moving function --------------------------------------------
SX_FREE = 0
DX_FREE = 1
BOTH_FREE = 2


#return true or false if the roation was sucsefull
#if not he rotate back in his original direction
def rotate(angle: int, speed_deg_s: float = 90, accel_deg_s2: float = 300, tol_deg: float = 2) -> bool:
    pkt = pycozmo.protocol_encoder.TurnInPlace(
        angle_rad=math.radians(angle),
        speed_rad_per_sec=math.radians(speed_deg_s),
        accel_rad_per_sec2=math.radians(accel_deg_s2),
        angle_tolerance_rad=math.radians(tol_deg),
        is_absolute=False
    )
    jhonny.angle = angle
    jhonny.jhonny_cli.conn.send(pkt)      # older PyCozmo versions: cli.send(pkt)
    time.sleep(abs(angle) / speed_deg_s + 0.5)   # wait for the turn to finish
    jhonny.change_orientation(ON_WHEEL_OR)
    return True


CALIBRATION_X_UNIT = 1.06


def move_x_unit(x: int) -> bool:
    cli = jhonny.jhonny_cli
    distance = abs(x) * UNIT

    if x < 0:
        rotate(180)
        x = abs(x)

    v = BASE_WHEEL_SPEED
    a = BASE_WHEEL_ACCEL
    speed = v if x >= 0 else -v

    ramp_distance = v**2 / (2 * a)
    if distance >= ramp_distance:
        t = distance / v + v / (2 * a)
    else:
        t = math.sqrt(2 * distance / a)
    t *= CALIBRATION_X_UNIT

    arrived = drive_until_stuck(cli, speed, a, t)
    if not arrived:
        climb_obstacle(cli)
    return arrived


GOTO_CALIBRATION = 1.14


def go_to_location(to_x: float, to_y: float) -> None:

    to_y *= GOTO_CALIBRATION
    #print(f"to_y = {to_y}")

    target = pycozmo.util.Pose(to_x, to_y, 0.0, angle_z=pycozmo.util.Angle(degrees=0.0))
    jhonny.jhonny_cli.go_to_pose(target, relative_to_robot=True)
    jhonny.change_orientation(ON_WHEEL_OR)


def drive_until_stuck(cli, speed, a, t, stall_frac=0.3, stall_time=0.4):
    """Guida per t secondi. Ritorna True se arriva in fondo, False se si blocca."""
    cli.drive_wheels(speed, speed, lwheel_acc=a, rwheel_acc=a)   # niente duration

    grace = abs(speed) / a + 0.3          # tempo per arrivare a velocità
    start = time.time()
    stalled_since = None
    while time.time() - start < t:
        if time.time() - start > grace:
            actual = (abs(cli.left_wheel_speed.mmps) +
                      abs(cli.right_wheel_speed.mmps)) / 2
            if actual < stall_frac * abs(speed):
                stalled_since = stalled_since or time.time()
                if time.time() - stalled_since > stall_time:
                    cli.stop_all_motors()
                    return False          # bloccato
            else:
                stalled_since = None
        time.sleep(0.03)

    cli.stop_all_motors()
    return True


def climb_obstacle(cli):
    cli.set_lift_height(pycozmo.robot.MAX_LIFT_HEIGHT.mm)   # 92 mm, braccia su
    time.sleep(1.0)                       # set_lift_height non blocca: aspetta
    cli.drive_wheels(40, 40, lwheel_acc=100, rwheel_acc=100)
    time.sleep(0.8)                       # braccia sopra l'ostacolo
    cli.set_lift_height(pycozmo.robot.MIN_LIFT_HEIGHT.mm)   # 32 mm, spingi giù
    time.sleep(1.0)
    cli.stop_all_motors()