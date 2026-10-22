from pymavlink import mavutil
from collections import Counter
import time

DOOR = "COM9"
BAUD = 115200

drone = mavutil.mavlink_connection(DOOR, baud=BAUD)

try:
    print("HEARTBEAT Watting...")
    drone.wait_heartbeat(timeout=10)
    print("Conexão estabelecida!")

    counting = Counter()
    begin = time.time()

    print("Monitorando mensagens por 15 segundos...")

    while time.time() - begin < 15:
        msg = drone.recv_match(blocking=True, timeout=1)

        if msg is not None:
            typeInf = msg.get_type()

            if typeInf != "BAD_DATA":
                counting[typeInf] += 1

    print("\nMensagens recebidas.")
    for typeInf, quantity in counting.most_common():
        print(f"{typeInf}: {quantity}")

except Exception as error:
    print("Erro: ", repr(error))

finally:
    drone.close()
