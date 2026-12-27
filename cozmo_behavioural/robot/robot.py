import pycozmo

#wrapper function for operating the robot (same concept as upperquoted )
#nevermind im tired, just use the client function in pycozmo
def restore_procedural_face(cli, env):
    if not env.face_is_clear:
        cli.clear_screen()
        env.expression = "procedural"
        env.face_is_clear = True