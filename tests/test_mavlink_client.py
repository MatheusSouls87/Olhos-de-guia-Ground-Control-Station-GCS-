from communication.mavlink_client import MavlinkClient
from communication.telemetry import Telemetry


class FakeMessage:
    def get_type(self):
        return "SYS_STATUS"

    battery_remaining = 85
    voltage_battery = 16800
    current_battery = 125


class FakeConnection:
    def recv_match(self, blocking=False):
        return FakeMessage()


def test_receive_message():
    client = MavlinkClient(port="SIMULADOR")
    telemetry = Telemetry()

    client.connection = FakeConnection()

    message = client.receive_message()

    if message and message.get_type() == "SYS_STATUS":
        telemetry.process_sys_status(message)

    print("Percentual:", telemetry.battery_percentage)
    print("Tensão:", telemetry.battery_voltage)
    print("Corrente:", telemetry.battery_current)


def main():
    print("Iniciando teste de recebimento MAVLink...\n")

    test_receive_message()


if __name__ == "__main__":
    main()