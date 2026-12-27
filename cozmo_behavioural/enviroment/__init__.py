# this part is appointed to updating the shared enviroments_variables data set using the sensors
# the robot as access as the fall or is_picked detection
# 
# each module is separatly concerned about their own area of competence as for the sensor which are
# given the APIs by pycozmo that are subordinate or wrapped in the sensor module, beside the camera
# handler which is concerned for the computer vision and IDing the element seen so for the tracking
# too. ending the listeng is a concern for the device acting as server for the robot since the robot 
# is lacking of microphones