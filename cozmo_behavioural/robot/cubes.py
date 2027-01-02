import pycozmo
import time
from shared.constants import deb, BLUEL, REDL, OFFL
from shared.enviroments_variables import enviroment_state


def identify_cube(client = enviroment_state.cli):
    pkt = pycozmo.protocol_encoder.CubeId(object_id=0)
    client.conn.send(pkt)
    # Set lights
    pkt = pycozmo.protocol_encoder.CubeLights(states=(BLUEL,OFFL,OFFL,OFFL))
    client.conn.send(pkt)

    # choose cube
    pkt = pycozmo.protocol_encoder.CubeId(object_id=1)
    client.conn.send(pkt)
    # Set lights
    pkt = pycozmo.protocol_encoder.CubeLights(states=(BLUEL,BLUEL,OFFL,OFFL))
    client.conn.send(pkt)

    # choose cube
    pkt = pycozmo.protocol_encoder.CubeId(object_id=2)
    client.conn.send(pkt)
    # Set lights
    pkt = pycozmo.protocol_encoder.CubeLights(states=(BLUEL,BLUEL,BLUEL,OFFL))
    client.conn.send(pkt)


def search_and_connect_cube(client):
    time.sleep(2.75)

    found_cubes = list(client.available_objects.keys())
    print("Devices found:", len(found_cubes), found_cubes)

    for seat, serial_number in enumerate(found_cubes[:3]):
        client.conn.send(pycozmo.protocol_encoder.ObjectConnect(factory_id=serial_number, object_id=seat))
        enviroment_state.id_cubes_found.append(serial_number)
        # Waitta moment (sorry im italian)
        time.sleep(2)

    # use the ids the robot gave back, otherwise no accel stream
    for cube_id in list(client.connected_objects):
        time.sleep(1)
        print("Streaming accel for cube", cube_id)
        client.conn.send(pycozmo.protocol_encoder.StreamObjectAccel(object_id=cube_id, enable=True))

    enviroment_state.number_of_cubes_found = len(enviroment_state.id_cubes_found)
    print(enviroment_state.number_of_cubes_found)
    identify_cube(client=client)
