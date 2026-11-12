"""
Arquivo: connection_panel.py
Descrição: Painel de conexão e estado do veículo.
Responsabilidade: Exibir o estado da comunicação MAVLink e informações básicas de conexão.
Projeto: Olhos de Águia
"""

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QComboBox,
    QHBoxLayout,
    QVBoxLayout,
    QGroupBox
)

from serial.tools import list_ports


class ConnectionPanel(QWidget):

    # Sinais para comunicação com a janela principal
    connect_requested = Signal(str, int)
    disconnect_requested = Signal()
    simulation_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setup_ui()
        self.refresh_ports()

    def setup_ui(self):
        main_layout = QVBoxLayout(self)

        connection_group = QGroupBox("Conexão com a Aeronave")
        connection_layout = QVBoxLayout(connection_group)

        # Seleção da porta
        port_layout = QHBoxLayout()

        port_label = QLabel("Porta:")
        self.port_combo = QComboBox()

        self.refresh_button = QPushButton("Atualizar portas")

        port_layout.addWidget(port_label)
        port_layout.addWidget(self.port_combo)
        port_layout.addWidget(self.refresh_button)

        # Seleção da velocidade
        baud_layout = QHBoxLayout()

        baud_label = QLabel("Baud rate:")
        self.baud_combo = QComboBox()

        baud_rates = ["57600", "115200", "230400", "460800", "921600"]
        self.baud_combo.addItems(baud_rates)
        self.baud_combo.setCurrentText("115200")

        baud_layout.addWidget(baud_label)
        baud_layout.addWidget(self.baud_combo)

        # Botões de conexão
        button_layout = QHBoxLayout()

        self.connect_button = QPushButton("Conectar")
        self.connect_button.setObjectName("primaryButton")

        self.disconnect_button = QPushButton("Desconectar")
        self.disconnect_button.setObjectName("dangerButton")

        self.simulation_button = QPushButton("Iniciar simulação")
        self.simulation_button.setObjectName("primaryButton")

        self.disconnect_button.setEnabled(False)

        button_layout.addWidget(self.connect_button)
        button_layout.addWidget(self.disconnect_button)
        button_layout.addWidget(self.simulation_button)

        # Estado da conexão
        self.status_label = QLabel("STATUS: Desconectado")
        self.status_label.setObjectName("connectionStatus")
        self.status_label.setProperty("state", "disconnected")

        connection_layout.addLayout(port_layout)
        connection_layout.addLayout(baud_layout)
        connection_layout.addLayout(button_layout)
        connection_layout.addWidget(self.status_label)

        main_layout.addWidget(connection_group)

        # Eventos dos botões
        self.refresh_button.clicked.connect(self.refresh_ports)
        self.connect_button.clicked.connect(self.request_connection)
        self.disconnect_button.clicked.connect(self.disconnect_requested.emit)
        self.simulation_button.clicked.connect(self.simulation_requested.emit)

    def refresh_ports(self):
        self.port_combo.clear()

        ports = list_ports.comports()

        for port in ports:
            self.port_combo.addItem(
                f"{port.device} - {port.description}",
                port.device
            )

        if not ports:
            self.port_combo.addItem("Nenhuma porta detectada", "")

        self.has_ports = bool(ports)
        self.connect_button.setEnabled(self.has_ports)

    def request_connection(self):
        port = self.port_combo.currentData()
        baud = int(self.baud_combo.currentText())

        if not port:
            return

        self.connect_requested.emit(port, baud)

    def _set_status(self, text, state):
        self.status_label.setText(text)
        self.status_label.setProperty("state", state)
        self.status_label.style().unpolish(self.status_label)
        self.status_label.style().polish(self.status_label)
        self.status_label.update()

    def set_connecting(self):
        self._set_status("STATUS: Conectando...", "connecting")
        self.connect_button.setEnabled(False)
        self.disconnect_button.setEnabled(False)
        self.simulation_button.setEnabled(False)

    def set_connected(self):
        self._set_status("STATUS: Conectado", "connected")
        self.connect_button.setEnabled(False)
        self.disconnect_button.setEnabled(True)
        self.simulation_button.setEnabled(False)

    def set_disconnected(self):
        self._set_status("STATUS: Desconectado", "disconnected")
        self.connect_button.setEnabled(self.has_ports)
        self.disconnect_button.setEnabled(False)
        self.simulation_button.setEnabled(True)

    def set_simulating(self):
        self._set_status("STATUS: Simulação ativa", "simulation")
        self.connect_button.setEnabled(False)
        self.disconnect_button.setEnabled(True)
        self.simulation_button.setEnabled(False)