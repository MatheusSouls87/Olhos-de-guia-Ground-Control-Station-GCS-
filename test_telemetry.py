from pymavlink import mavutil

DOOR = "COM9"
BAUD = 115200

drone = mavutil.mavlink_connection(DOOR, baud=BAUD)

try:
    print("HEARTBEAT waitting...")
    drone.wait_heartbeat(timeout=10)
    print("Connected.")

    print("Waitting position...")
    menssage = drone.recv_match(type="GLOBAL_POSITION_INT", blocking=True, timeout=10)

    if menssage is None:
        print("Position don't received.")
    else:
        latitude = menssage.lat / 1e7
        longitude = menssage.lon / 1e7
        altitude = menssage.relative_alt / 1000

        print(f"Latitude: {latitude:.7f}")
        print(f"Longitude: {longitude:.7f}")
        print(f"Altitude relativa: {altitude:.2f} m")

except Exception as error:
    print("Erro: ", repr(error))

finally:
    drone.close()