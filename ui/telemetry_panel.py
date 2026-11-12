"""Painel de dados em tempo real e eventos de diagnóstico MAVLink."""
from datetime import datetime

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QGridLayout, QGroupBox, QLabel, QPlainTextEdit,
    QHBoxLayout, QPushButton
)


class TelemetryPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.values = {}
        self.setup_ui()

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
        self.event_log.setPlaceholderText("As mensagens relevantes recebidas do autopiloto aparecerão aqui.")
        self.event_log.setMinimumHeight(350)
        layout.addWidget(self.event_log, 1)

    def update_data(self, telemetry, connected):
        self.values["vehicle"].setText(
            ("Conectado • Armado" if telemetry.armed else "Conectado • Desarmado")
            if connected and telemetry.armed is not None
            else ("Conectado • Estado de armar desconhecido" if connected else "Sem heartbeat")
        )
        fix_names = {0: "Sem GPS", 1: "Sem fix", 2: "2D", 3: "3D", 4: "DGPS", 5: "RTK float", 6: "RTK fix"}
        fix = fix_names.get(telemetry.gps_fix_type, "Aguardando dados")
        sats = f" • {telemetry.satellites_visible} satélites" if telemetry.satellites_visible is not None else ""
        self.values["gps"].setText(f"{fix}{sats}")
        if telemetry.latitude is not None and telemetry.longitude is not None:
            self.values["position"].setText(f"{telemetry.latitude:.6f}, {telemetry.longitude:.6f}")
        else:
            self.values["position"].setText("-- / --")
        self.values["altitude"].setText(f"{telemetry.altitude:.1f} m" if telemetry.altitude is not None else "-- m")
        self.values["speed"].setText(f"{telemetry.ground_speed:.1f} m/s" if telemetry.ground_speed is not None else "-- m/s")
        parts = []
        if telemetry.battery_percentage is not None:
            parts.append(f"{telemetry.battery_percentage}%")
        if telemetry.battery_voltage is not None:
            parts.append(f"{telemetry.battery_voltage / 1000:.2f} V")
        if telemetry.battery_current is not None:
            parts.append(f"{telemetry.battery_current / 100:.2f} A")
        self.values["battery"].setText(" • ".join(parts) if parts else "Dados indisponíveis")

    def add_event(self, message_type, description, severity="info"):
        timestamp = datetime.now().strftime("%H:%M:%S")
        prefix = {"warning": "[AVISO]", "error": "[ERRO]"}.get(severity, "[INFO]")
        self.event_log.appendPlainText(f"{timestamp} {prefix} {message_type}: {description}")

    def clear_log(self):
        self.event_log.clear()
