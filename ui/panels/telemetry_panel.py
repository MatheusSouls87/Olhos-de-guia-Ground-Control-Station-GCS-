"""
Arquivo: telemetry_panel.py
Descrição: Painel de dados em tempo real e eventos de diagnóstico MAVLink.
Responsabilidade: Processar mensagens recebidas, monitorar a telemetria e
apresentar os dados e eventos na interface.
Projeto: Olhos de Águia
"""

from datetime import datetime
from time import monotonic

from PySide6.QtCore import QTimer, Signal
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QGridLayout,
    QGroupBox,
    QLabel,
    QPlainTextEdit,
    QHBoxLayout,
    QPushButton,
)

from communication.telemetry import Telemetry

class TelemetryPanel(QWidget):
    telemetry_updated = Signal(object, bool)
    battery_updated = Signal(object, object)
    battery_reset = Signal()
    status_changed = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)

        self.values = {}
        self.telemetry = Telemetry()
        self.mavlink_client = None

        self.telemetry_interval = 100
        self.heartbeat_timeout = 3.0
        self.battery_timeout = 3.0

        self.last_heartbeat_time = None
        self.last_battery_message_time = None
        self.vehicle_connected = False
        self._last_event_times = {}
        self._seen_battery_message = False

        self.setup_ui()

        self.telemetry_timer = QTimer(self)
        self.telemetry_timer.setInterval(self.telemetry_interval)
        self.telemetry_timer.timeout.connect(self.update_telemetry)

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 4, 0, 0)
        layout.setSpacing(10)

        title = QLabel("DADOS DE TELEMETRIA")
        title.setObjectName("sectionTitle")
        layout.addWidget(title)

        grid = QGridLayout()
        grid.setSpacing(8)

        metrics = [
            ("vehicle", "VEÍCULO", "Aguardando heartbeat"),
            ("gps", "GPS", "Sem dados"),
            ("position", "POSIÇÃO", "-- / --"),
            ("altitude", "ALTITUDE RELATIVA", "-- m"),
            ("speed", "VELOCIDADE", "-- m/s"),
            ("battery", "BATERIA / ENERGIA", "Sem dados"),
        ]

        for index, (key, heading, initial) in enumerate(metrics):
            card = QGroupBox(heading)
            card_layout = QVBoxLayout(card)

            value = QLabel(initial)
            value.setObjectName("telemetryValue")
            value.setWordWrap(True)

            card_layout.addWidget(value)
            self.values[key] = value
            grid.addWidget(card, index // 3, index % 3)

        layout.addLayout(grid)

        log_header = QHBoxLayout()
        log_title = QLabel("EVENTOS E DIAGNÓSTICO MAVLINK")
        log_title.setObjectName("sectionTitle")
        log_header.addWidget(log_title)
        log_header.addStretch()

        clear_button = QPushButton("Limpar")
        clear_button.clicked.connect(self.clear_log)
        log_header.addWidget(clear_button)
        layout.addLayout(log_header)

        self.event_log = QPlainTextEdit()
        self.event_log.setReadOnly(True)
        self.event_log.setMaximumBlockCount(500)
        self.event_log.setPlaceholderText(
            "As mensagens relevantes recebidas do autopiloto aparecerão aqui."
        )
        self.event_log.setMinimumHeight(350)
        layout.addWidget(self.event_log, 1)

    def start_monitoring(self, mavlink_client):
        self.telemetry_timer.stop()
        self.mavlink_client = None
        self.telemetry.reset()
        self.mavlink_client = mavlink_client

        self.last_heartbeat_time = None
        self.last_battery_message_time = None
        self.vehicle_connected = False
        self._last_event_times.clear()
        self._seen_battery_message = False

        self.battery_reset.emit()
        self._refresh_display()
        self.add_event(
            "CONEXÃO",
            "Monitoramento iniciado; aguardando mensagens do autopiloto.",
        )

        self.telemetry_timer.start()

    def stop_monitoring(self, disconnect_client=False):
        self.telemetry_timer.stop()

        if disconnect_client and self.mavlink_client is not None:
            self.mavlink_client.disconnect()

        self.mavlink_client = None
        self.telemetry.reset()
        self.battery_reset.emit()

        self.last_heartbeat_time = None
        self.last_battery_message_time = None
        self.vehicle_connected = False
        self._last_event_times.clear()
        self._seen_battery_message = False

        self._refresh_display()
        self.status_changed.emit("STATUS: Desconectado")
        self.add_event("CONEXÃO", "Monitoramento encerrado.")

    def update_telemetry(self):
        if self.mavlink_client is None:
            return

        for _ in range(50):
            message = self.mavlink_client.receive_message()
            if message is None:
                break

            if not self.mavlink_client.is_target_message(message):
                continue

            message_type = message.get_type()
            now = monotonic()

            if message_type == "HEARTBEAT":
                self.last_heartbeat_time = now
                self.telemetry.process_heartbeat(message)

                if not self.vehicle_connected:
                    self.vehicle_connected = True
                    self.status_changed.emit("STATUS: Conectado")
                    self.add_event(
                        "HEARTBEAT",
                        "Comunicação com o autopiloto estabelecida.",
                    )

            elif message_type == "SYS_STATUS":
                first_battery_message = (
                    self.last_battery_message_time is None
                )
                self.telemetry.process_sys_status(message)
                self.last_battery_message_time = now
                self._emit_battery_update()

                if first_battery_message:
                    self.add_event(
                        "SYS_STATUS",
                        "Mensagem recebida. Verifique os campos de bateria exibidos no painel.",
                    )

            elif message_type == "BATTERY_STATUS":
                self.telemetry.process_battery_status(message)
                self.last_battery_message_time = now
                self._emit_battery_update()

                if not self._seen_battery_message:
                    self.add_event(
                        "BATTERY_STATUS",
                        "Mensagem de bateria recebida; dados atualizados pelo pacote de bateria.",
                    )
                    self._seen_battery_message = True

            elif message_type == "GPS_RAW_INT":
                self.telemetry.process_gps_raw_int(message)
                self._log_throttled(
                    "GPS_RAW_INT",
                    "Dados brutos de GPS recebidos.",
                    5.0,
                )

            elif message_type == "GLOBAL_POSITION_INT":
                self.telemetry.process_global_position_int(message)
                self._log_throttled(
                    "GLOBAL_POSITION_INT",
                    "Posição e velocidade atualizadas.",
                    5.0,
                )

            elif message_type == "STATUSTEXT":
                text = getattr(message, "text", "")
                if isinstance(text, bytes):
                    text = text.decode("utf-8", errors="replace")
                text = str(text).strip("\x00 ")

                severity_value = getattr(message, "severity", 6)
                severity = (
                    "error" if severity_value <= 3
                    else "warning" if severity_value <= 4
                    else "info"
                )
                self.add_event(
                    "STATUSTEXT",
                    text or "Mensagem sem texto",
                    severity,
                )

        self._check_timeouts()
        self._refresh_display()

    def _check_timeouts(self):
        now = monotonic()

        if (
            self.last_heartbeat_time is not None
            and now - self.last_heartbeat_time > self.heartbeat_timeout
        ):
            self.vehicle_connected = False
            self.status_changed.emit("STATUS: Sem comunicação")
            self.add_event(
                "HEARTBEAT",
                "Tempo limite excedido; sem heartbeat recente.",
                "warning",
            )
            self.last_heartbeat_time = None

            self.telemetry.reset_battery()
            self.battery_reset.emit()
            self.last_battery_message_time = None

        if (
            self.last_battery_message_time is not None
            and now - self.last_battery_message_time > self.battery_timeout
        ):
            self.telemetry.reset_battery()
            self.battery_reset.emit()
            self.last_battery_message_time = None
            self.add_event(
                "BATERIA",
                "Nenhuma mensagem de bateria recebida dentro do intervalo esperado; dados de bateria limpos.",
                "warning",
            )

    def _emit_battery_update(self):
        self.battery_updated.emit(
            self.telemetry.battery_percentage,
            self.telemetry.battery_voltage,
        )

    def _refresh_display(self):
        self.update_data(self.telemetry, self.vehicle_connected)
        self.telemetry_updated.emit(
            self.telemetry,
            self.vehicle_connected,
        )

    def update_data(self, telemetry, connected):
        self.values["vehicle"].setText(
            (
                "Conectado • Armado"
                if telemetry.armed
                else "Conectado • Desarmado"
            )
            if connected and telemetry.armed is not None
            else (
                "Conectado • Estado de armar desconhecido"
                if connected
                else "Sem heartbeat"
            )
        )

        fix_names = {
            0: "Sem GPS",
            1: "Sem fix",
            2: "2D",
            3: "3D",
            4: "DGPS",
            5: "RTK float",
            6: "RTK fix",
        }
        fix = fix_names.get(
            telemetry.gps_fix_type,
            "Aguardando dados",
        )
        sats = (
            f" • {telemetry.satellites_visible} satélites"
            if telemetry.satellites_visible is not None
            else ""
        )
        self.values["gps"].setText(f"{fix}{sats}")

        if (
            telemetry.latitude is not None
            and telemetry.longitude is not None
        ):
            self.values["position"].setText(
                f"{telemetry.latitude:.6f}, {telemetry.longitude:.6f}"
            )
        else:
            self.values["position"].setText("-- / --")

        self.values["altitude"].setText(
            f"{telemetry.altitude:.1f} m"
            if telemetry.altitude is not None
            else "-- m"
        )
        self.values["speed"].setText(
            f"{telemetry.ground_speed:.1f} m/s"
            if telemetry.ground_speed is not None
            else "-- m/s"
        )

        parts = []
        if telemetry.battery_percentage is not None:
            parts.append(f"{telemetry.battery_percentage}%")
        if telemetry.battery_voltage is not None:
            parts.append(f"{telemetry.battery_voltage / 1000:.2f} V")
        if telemetry.battery_current is not None:
            parts.append(f"{telemetry.battery_current / 100:.2f} A")

        self.values["battery"].setText(
            " • ".join(parts) if parts else "Dados indisponíveis"
        )

    def add_event(self, message_type, description, severity="info"):
        timestamp = datetime.now().strftime("%H:%M:%S")
        prefix = {
            "warning": "[AVISO]",
            "error": "[ERRO]",
        }.get(severity, "[INFO]")
        self.event_log.appendPlainText(
            f"{timestamp} {prefix} {message_type}: {description}"
        )

    def _log_throttled(self, key, description, interval):
        now = monotonic()
        previous = self._last_event_times.get(key, 0)

        if now - previous >= interval:
            self.add_event(key, description)
            self._last_event_times[key] = now

    def clear_log(self):
        self.event_log.clear()
