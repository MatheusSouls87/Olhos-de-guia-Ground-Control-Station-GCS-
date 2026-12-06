"""
Arquivo: mavlink_client.py
Descrição: Gerencia a comunicação com o autopiloto por MAVLink.
Responsabilidade: Estabelecer conexão, receber mensagens e transferir missões.
Projeto: Olhos de Águia
"""

from pymavlink import mavutil


class MavlinkClient:

    def __init__(self, port, baud=115200):
        self.port = port
        self.baud = baud

        self.connection = None

        self.target_system = None
        self.target_component = None

    def connect(self, timeout=10):
        try:
            print(f"Tentando conexão em {self.port}...")

            self.connection = mavutil.mavlink_connection(self.port, baud=self.baud)

            heartbeat = self.connection.wait_heartbeat(timeout=timeout)

            if heartbeat is None:
                print("Timeout: HEARTBEAT NÃO RECEBIDO.")

                self.disconnect()
                return False
            
            self.target_system = self.connection.target_system
            self.target_component = self.connection.target_component

            print("Conexão MAVLink estabelecida!")
            print(f"Sistema: {self.target_system}")
            print(f"Component: {self.target_component}")

            self.connection.mav.request_data_stream_send(
            self.target_system,
            self.target_component,
            mavutil.mavlink.MAV_DATA_STREAM_ALL,
            4,  # 4 Hz
            1,  # start
)

            return True

        except Exception as error:
            print(f"Erro na conexão: {error}")
            self.disconnect()
            return False

    def receive_message(self):
        if self.connection is None:
            return None

        try:
            message = self.connection.recv_match(
                blocking=False
            )

            return message

        except Exception as error:
            print(f"Erro ao receber mensagem MAVLink: {error}")
            return None
    
    def disconnect(self):
        if self.connection is not None:
            try:
                self.connection.close()
                print("Conexão MAVLink encerrada.")

            except Exception as error:
                print(f"Erro ao encerrar conexão: {error}")

            finally:
                self.connection = None
        
        self.target_system = None
        self.target_component = None
    
    def is_target_message(self, message):
        if self.target_system is None:
            return False

        source_system = message.get_srcSystem()
        source_component = message.get_srcComponent()

        autopilot_component = mavutil.mavlink.MAV_COMP_ID_AUTOPILOT1

        return (
            source_system == self.target_system
            and source_component == autopilot_component
        )