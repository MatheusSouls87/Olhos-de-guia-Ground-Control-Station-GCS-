
import sys
from unittest.mock import patch

from PySide6.QtWidgets import QApplication
from app.main_window import MainWindow


class FakeMessage:
    def __init__(
        self,
        message_type,
        source_system=1,
        source_component=1,
        **kwargs
    ):
        self.message_type = message_type
        self.source_system = source_system
        self.source_component = source_component

        for key, value in kwargs.items():
            setattr(self, key, value)

    def get_type(self):
        return self.message_type

    def get_srcSystem(self):
        return self.source_system

    def get_srcComponent(self):
        return self.source_component

class FakeClient:
    def __init__(self):
        self.messages = []
        self.disconnected = False
        self.target_system = 1
        self.target_component = 1

    def receive_message(self):
        if self.messages:
            return self.messages.pop(0)
        return None

    def disconnect(self):
        self.disconnected = True

    def is_target_message(self, message):
        return (
            message.get_srcSystem() == self.target_system
            and message.get_srcComponent() == 1
        )


def main():
    app = QApplication.instance() or QApplication(sys.argv)
    window = MainWindow()

    client = FakeClient()
    clock = [100.0]

    with patch("app.main_window.monotonic", side_effect=lambda: clock[0]):

        window.start_telemetry_monitoring(client)

        # Testa rejeição de mensagens de outras origens
        client.messages.extend([
            FakeMessage(
                "HEARTBEAT",
                source_system=2,
                source_component=1
            ),
            FakeMessage(
                "HEARTBEAT",
                source_system=1,
                source_component=2
            )
        ])

        # Testa rejeição de SYS_STATUS de outras origens
        client.messages.extend([
            FakeMessage(
                "SYS_STATUS",
                source_system=2,
                source_component=1,
                battery_remaining=20,
                voltage_battery=12000,
                current_battery=500
            ),
            FakeMessage(
                "SYS_STATUS",
                source_system=1,
                source_component=2,
                battery_remaining=10,
                voltage_battery=11000,
                current_battery=600
            )
        ])

        window.update_telemetry()

        print("\n=== REJEIÇÃO DE TELEMETRIA EXTERNA ===")
        print(f"Percentual: {window.battery_widget.percentage_label.text()}")

        assert window.battery_widget.percentage_label.text() == "--%"
        assert window.last_sys_status_time is None

        window.update_telemetry()

        print("=== REJEIÇÃO DE MENSAGENS ===")
        print(window.info_label.text())

        assert window.info_label.text() == "STATUS: Desconectado"
        assert window.last_heartbeat_time is None

        # Recebimento normal
        client.messages.extend([
            FakeMessage("HEARTBEAT"),
            FakeMessage(
                "SYS_STATUS",
                battery_remaining=85,
                voltage_battery=16800,
                current_battery=125
            )
        ])

        window.update_telemetry()

        print("=== RECEBIMENTO NORMAL ===")
        print(window.info_label.text())
        print(f"Percentual: {window.battery_widget.percentage_label.text()}")

        assert window.info_label.text() == "STATUS: Conectado"
        assert window.battery_widget.percentage_label.text() == "85%"

        # Simula ausência de HEARTBEAT por mais de 3 segundos
        clock[0] += 4.0
        window.update_telemetry()

        print("\n=== PERDA DE COMUNICAÇÃO ===")
        print(window.info_label.text())
        print(f"Percentual: {window.battery_widget.percentage_label.text()}")

        assert window.info_label.text() == "STATUS: Sem comunicação"
        assert window.battery_widget.percentage_label.text() == "--%"

        # Simula recuperação da comunicação
        client.messages.extend([
            FakeMessage("HEARTBEAT"),
            FakeMessage(
                "SYS_STATUS",
                battery_remaining=85,
                voltage_battery=16800,
                current_battery=125
            )
        ])

        window.update_telemetry()

        print("\n=== RECUPERAÇÃO DA COMUNICAÇÃO ===")
        print(window.info_label.text())
        print(f"Percentual: {window.battery_widget.percentage_label.text()}")

        assert window.info_label.text() == "STATUS: Conectado"
        assert window.battery_widget.percentage_label.text() == "85%"

    window.stop_telemetry_monitoring()
    window.close()

    print("\nTodos os testes passaram!")


if __name__ == "__main__":
    main()