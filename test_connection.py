from pymavlink import mavutil

DOOR = "COM9"
BAUD = 115200

print("Try conecting...")

drone = mavutil.mavlink_connection(DOOR, baud=BAUD)
print("Object connection created.")

try:

    print("HeartBeat waiting...")
    drone.wait_heartbeat(timeout=10)
    print("HeartBeat received!")
    #print("System: ", drone.target_system)
    #print("Component: ", drone.mavlink_component)

except Exception as error:
    #print("Connection don't is found.")
    print("Type: ", type(error).__name__)
    print("Detail: ", repr(error))

finally:
    drone.close()
    #print("Connection disconnected.")