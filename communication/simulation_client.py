
class SimulatedMessage:
    """Representa uma mensagem MAVLink fictícia."""

    def __init__(
        self,
        message_type,
        battery_percentage=100,
        voltage=16800,
        current=1200,
        system=1,
        component=1
    ):
        self.message_type = message_type
        self.system = system
        self.component = component

        self.battery_remaining = battery_percentage
        self.voltage_battery = voltage
        self.current_battery = current

    def get_type(self):
        return self.message_type

    def get_srcSystem(self):
        return self.system

    def get_srcComponent(self):
        return self.component


class SimulationClient:
    """Gera mensagens fictícias para testar a telemetria."""

    def __init__(self):
        self.connected = False
        self.message_count = 0

        self.target_system = 1
        self.target_component = 1

        self.battery_percentage = 100
        self.battery_decrease_interval = 50

    def connect(self):
        self.connected = True
        self.message_count = 0
        self.battery_percentage = 100

        print("Simulação MAVLink iniciada!")
        return True

    def receive_message(self):
        if not self.connected:
            return None

        self.message_count += 1

        # Reduz 1% a cada 50 chamadas (aproximadamente 5 segundos).
        if (
            self.message_count % self.battery_decrease_interval == 0
            and self.battery_percentage > 0
        ):
            self.battery_percentage -= 1

        # HEARTBEAT a cada 10 chamadas.
        if self.message_count % 10 == 0:
            return SimulatedMessage("HEARTBEAT")

        # Simula a redução da tensão conforme a bateria diminui.
        voltage = 14000 + (self.battery_percentage * 28)

        return SimulatedMessage(
            "SYS_STATUS",
            battery_percentage=self.battery_percentage,
            voltage=voltage,
            current=1200
        )

    def is_target_message(self, message):
        return (
            message.get_srcSystem() == self.target_system
            and message.get_srcComponent() == self.target_component
        )

    def disconnect(self):
        self.connected = False
        print("Simulação MAVLink encerrada!")
