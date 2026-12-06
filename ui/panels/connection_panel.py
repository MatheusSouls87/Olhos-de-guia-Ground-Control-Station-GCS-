"""
Arquivo: connection_panel.py
Descrição: Painel e gerenciamento da conexão com a aeronave.
Responsabilidade: Interface de conexão, gerenciamento da thread de conexão,
simulação e ciclo de vida do cliente MAVLink.
Projeto: Olhos de Águia
"""

from PySide6.QtCore import QThread, Signal
from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QComboBox,
    QHBoxLayout,
    QVBoxLayout,
    QGroupBox,
)

from serial.tools import list_ports

from communication.connection_worker import ConnectionWorker
from communication.simulation_client import SimulationClient

class ConnectionPanel(QWidget):
    connect_requested = Signal(str, int)
    disconnect_requested = Signal()
    simulation_requested = Signal()
    
    client_ready = Signal(object)
    connection_status_changed = Signal(str)
    connection_state_changed = Signal(str)
    connection_failed = Signal(str)
    shutdown_ready = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)

        self.connection_thread = None
        self.connection_worker = None
        self.mavlink_client = None
        self._closing = False
        self.has_ports = False

        self.setup_ui()
        self.refresh_ports()

        self.connect_requested.connect(self.start_connection)
        self.simulation_requested.connect(self.start_simulation)

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)

        panel_widget = QWidget()
        panel_layout = QVBoxLayout(panel_widget)
        panel_layout.setContentsMargins(0, 0, 0, 0)
        panel_layout.setSpacing(10)

        header_label = QLabel("Conexão com a Aeronave")
        header_label.setStyleSheet("font-size: 14px; font-weight: bold;")

        self.status_label = QLabel("STATUS: Desconectado")
        self.status_label.setProperty("state", "disconnected")

        port_layout = QHBoxLayout()
        port_layout.addWidget(QLabel("Porta:"))

        self.port_combo = QComboBox()
        self.refresh_button = QPushButton("Atualizar portas")

        port_layout.addWidget(self.port_combo)
        port_layout.addWidget(self.refresh_button)

        baud_layout = QHBoxLayout()
        baud_layout.addWidget(QLabel("Baud rate:"))

        self.baud_combo = QComboBox()
        self.baud_combo.addItems(["57600", "115200", "230400", "460800", "921600"])
        self.baud_combo.setCurrentText("115200")
        baud_layout.addWidget(self.baud_combo)

        button_layout = QHBoxLayout()

        self.connect_button = QPushButton("Conectar")
        self.connect_button.setFixedHeight(40)

        self.disconnect_button = QPushButton("Desconectar")
        self.disconnect_button.setFixedHeight(40)
        self.disconnect_button.setEnabled(False)

        self.simulation_button = QPushButton("Iniciar simulação")
        self.simulation_button.setFixedHeight(40)

        button_layout.addWidget(self.connect_button)
        button_layout.addWidget(self.disconnect_button)
        button_layout.addWidget(self.simulation_button)

        panel_layout.addWidget(header_label)
        panel_layout.addWidget(self.status_label)
        panel_layout.addLayout(port_layout)
        panel_layout.addLayout(baud_layout)
        panel_layout.addLayout(button_layout)
        panel_layout.addStretch()

        main_layout.addWidget(panel_widget)

        self.refresh_button.clicked.connect(self.refresh_ports)
        self.connect_button.clicked.connect(self.request_connection)
        self.disconnect_button.clicked.connect(self.disconnect_requested.emit)
        self.simulation_button.clicked.connect(self.simulation_requested.emit)

    def refresh_ports(self):
        self.port_combo.clear()
        ports = list_ports.comports()

        for port in ports:
            self.port_combo.addItem(f"{port.device} - {port.description}", port.device,)

        if not ports:
            self.port_combo.addItem("Nenhuma porta detectada", "")

        self.has_ports = bool(ports)
        self.connect_button.setEnabled(self.has_ports and self.mavlink_client is None and not self.is_connection_running()
        )

    def request_connection(self):
        port = self.port_combo.currentData()
        if not port:
            return

        baud = int(self.baud_combo.currentText())
        self.connect_requested.emit(port, baud)

    def is_connection_running(self):
        return (
            self.connection_thread is not None
            and self.connection_thread.isRunning()
        )

    def _set_status(self, text, state):
        self.status_label.setText(text)
        self.status_label.setProperty("state", state)
        self.status_label.style().unpolish(self.status_label)
        self.status_label.style().polish(self.status_label)
        self.status_label.update()
        self.connection_status_changed.emit(text)
        self.connection_state_changed.emit(state)

    def set_connecting(self):
        self._set_status("STATUS: Conectando...", "connecting")
        self.connect_button.setEnabled(False)
        self.disconnect_button.setEnabled(False)
        self.simulation_button.setEnabled(False)
        self.refresh_button.setEnabled(False)

    def set_connected(self):
        self._set_status("STATUS: Conectado", "connected")
        self.connect_button.setEnabled(False)
        self.disconnect_button.setEnabled(True)
        self.simulation_button.setEnabled(False)
        self.refresh_button.setEnabled(False)

    def set_disconnected(self):
        self._set_status("STATUS: Desconectado", "disconnected")
        self.connect_button.setEnabled(self.has_ports)
        self.disconnect_button.setEnabled(False)
        self.simulation_button.setEnabled(True)
        self.refresh_button.setEnabled(True)

    def set_simulating(self):
        self._set_status("STATUS: Simulação ativa", "simulation")
        self.connect_button.setEnabled(False)
        self.disconnect_button.setEnabled(True)
        self.simulation_button.setEnabled(False)
        self.refresh_button.setEnabled(False)

    def set_error(self, message="STATUS: Falha na conexão"):
        self._set_status(message, "error")
        self.connect_button.setEnabled(self.has_ports)
        self.disconnect_button.setEnabled(False)
        self.simulation_button.setEnabled(True)
        self.refresh_button.setEnabled(True)

    def start_connection(self, port, baud):
        if self._closing or self.is_connection_running():
            return
        if self.mavlink_client is not None:
            return

        self.set_connecting()

        self.connection_thread = QThread(self)
        self.connection_worker = ConnectionWorker(port, baud)
        self.connection_worker.moveToThread(self.connection_thread)

        self.connection_thread.started.connect(self.connection_worker.run)

        self.connection_worker.connection_succeeded.connect(
            self._on_connection_succeeded
        )
        self.connection_worker.connection_failed.connect(
            self._on_connection_failed
        )

        self.connection_worker.finished.connect(self.connection_thread.quit)
        self.connection_worker.finished.connect(
            self.connection_worker.deleteLater
        )
        self.connection_thread.finished.connect(self._on_thread_finished)
        self.connection_thread.finished.connect(
            self.connection_thread.deleteLater
        )

        self.connection_thread.start()

    def _on_connection_succeeded(self, mavlink_client):
        if self._closing:
            mavlink_client.disconnect()
            return

        self.mavlink_client = mavlink_client
        self.set_connected()
        self.client_ready.emit(mavlink_client)

    def _on_connection_failed(self, error_message):
        self.set_error("STATUS: Falha na conexão")
        self.connection_failed.emit(str(error_message))

    def _on_thread_finished(self):
        self.connection_worker = None
        self.connection_thread = None

        if self._closing:
            self.shutdown_ready.emit()

    def start_simulation(self):
        if self._closing or self.is_connection_running():
            return
        if self.mavlink_client is not None:
            return

        client = SimulationClient()
        try:
            connected = client.connect()
        except Exception as error:
            self.set_error("STATUS: Falha na simulação")
            self.connection_failed.emit(str(error))
            return

        if not connected:
            self.set_error("STATUS: Falha na simulação")
            self.connection_failed.emit("Não foi possível iniciar a simulação.")
            return

        self.mavlink_client = client
        self.set_simulating()
        self.client_ready.emit(client)

    def disconnect_vehicle(self):
        client = self.mavlink_client
        self.mavlink_client = None

        if client is not None:
            try:
                client.disconnect()
            except Exception as error:
                self.connection_failed.emit(
                    f"Erro ao encerrar a conexão: {error}"
                )

        self.set_disconnected()

    def prepare_shutdown(self):
        """
        Retorna True quando a janela pode fechar imediatamente.
        Se uma conexão ainda estiver sendo estabelecida, aguarda a thread.
        """
        self._closing = True

        if self.is_connection_running():
            self.setEnabled(False)
            return False

        self.disconnect_vehicle()
        return True