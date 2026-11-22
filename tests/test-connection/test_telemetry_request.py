from pymavlink import mavutil
from collections import Counter
import time

DOOR = "COM9"
BAUD = 115200

drone = mavutil.mavlink_connection(DOOR, baud=BAUD)

try:
        print("Aguardando HEARTBEAT...")
        drone.wait_heartbeat(timeout=10)

        print("Conexão estabelecida!")
        print("Sistema: ", drone.target_component)
        print("Componente: ", drone.target_component)

        drone.mav.command_long_send(
                drone.target_system,
                drone.target_component,
                mavutil.mavlink.MAV_CMD_SET_MESSAGE_INTERVAL,
                0,
                33,
                1000000,
                0,0,0,0,0
        )

        drone.mav.command_long_send(
                drone.target_system,
                drone.target_component,
                mavutil.mavlink.MAV_CMD_SET_MESSAGE_INTERVAL,
                0,
                24,
                1000000,
                0,0,0,0,0
        )

        print("Solicitações enviadas.")
        print("Monitorando por 15 segundos...")

        counting = Counter()

        begin = time.time()

        while time.time() - begin < 15:
                msg = drone.recv_match ( 
                        blocking=True,
                        timeout=1
                )

                if msg is None:
                        continue

                typeInf = msg.get_type()

                if typeInf == "BAD_TIME":
                        continue

                counting[typeInf] += 1

                if typeInf == "GLOBAL_POSITION_INT":
                        print(
                                "POSIÇÃO: ",
                                f"lat={msg.lat / 1e7:.7f}",
                                f"lon={msg.lon / 1e7:.7f}",
                                f"alt_rel={msg.relative_alt / 1000:.2f}m"
                        )

                elif typeInf == "GPS_RAW_INT":
                        print(
                                "GPS: ",
                                f"fix={msg.fix_type}",
                                f"sats={msg.satellites_visible}",
                                f"lat={msg.lat / 1e7:.7f}",
                                f"lon={msg.lon / 1e7:.7f}"
                        )

        print("\nResumo das mensagens: ")
        for typeInf, quantity in counting.most_common():
                print(f"{typeInf}: {quantity}")

except Exception as error:
        print("Erro: ", repr(error))

finally:
        drone.close()
        print("Conexão encerrada.")

# try:
#     drone.wait_heartbeat(timeout=10)

#     print("Tipo do objeto: ", type(drone))
#     print("Tipo do objeto MAVLing: ", type(drone.mav))
#     print("Método disponível: ", hasattr(drone.mav, "command_long_send"))

# finally:
#     drone.close()