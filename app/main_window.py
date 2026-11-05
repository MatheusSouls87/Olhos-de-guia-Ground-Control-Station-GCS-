"""
Arquivo: main_window.py
Descrição: Define a janela principal da aplicação.
Responsabilidade: Organizar os painéis, menus e componentes da interface gráfica.
Projeto: Olhos de Águia
"""

import sys
from PySide6.QtCore import QTimer, QThread
from communication.mavlink_client import MavlinkClient
from communication.telemetry import Telemetry
from PySide6.QtGui import QAction
from PySide6.QtWidgets import QApplication, QHBoxLayout, QLabel, QMainWindow, QTabWidget, QVBoxLayout, QWidget, QTabBar
from ui.mission_panel import MissionEditorTab
from ui.battery_widget import BatteryWidget
from time import monotonic
from communication.connection_worker import ConnectionWorker
from ui.connection_panel import ConnectionPanel
from communication.simulation_client import SimulationClient

class MainWindow(QMainWindow):

  def __init__(self):
    super().__init__()

    self.connection_thread = None
    self.connection_worker = None
    self._closing = False

    self.init_ui()
    self.setup_menus()
    self.setup_upper_text_bar()
    self.setup_tabs()

    # Comunicação e telemetria
    self.mavlink_client = None
    self.telemetry = Telemetry()

    self.last_sys_status_time = None
    self.sys_status_timeout = 3.0

    # Monitoramento do HEARTBEAT
    self.last_heartbeat_time = None
    self.heartbeat_timeout = 3.0
    self.vehicle_connected = False

    # Temporizador para leitura periódica das mensagens
    self.telemetry_timer = QTimer(self)
    self.telemetry_timer.setInterval(100)
    self.telemetry_timer.timeout.connect(self.update_telemetry)
  
  def start_telemetry_monitoring(self, mavlink_client):
    # Limpa possíveis dados da conexão anterior
    self.telemetry.reset_battery()
    self.battery_widget.reset_battery()

    # Registra o novo cliente
    self.mavlink_client = mavlink_client

    self.last_sys_status_time = None
    self.last_heartbeat_time = None
    self.vehicle_connected = False

    self.telemetry_timer.start()
  
  def update_telemetry(self):
    if self.mavlink_client is None:
        return

    # Processa as mensagens disponíveis
    for _ in range(50):
        message = self.mavlink_client.receive_message()

        if message is None:
            break

        if (message.get_type() == "HEARTBEAT" 
            and self.mavlink_client.is_target_message(message)):
            self.last_heartbeat_time = monotonic()

            if not self.vehicle_connected:
                self.vehicle_connected = True
                self.info_label.setText("STATUS: Conectado")

        if (message.get_type() == "SYS_STATUS" 
            and self.mavlink_client.is_target_message(message)):
            self.telemetry.process_sys_status(message)

            self.last_sys_status_time = monotonic()

            self.battery_widget.update_battery(
                self.telemetry.battery_percentage,
                self.telemetry.battery_voltage
            )

    # Verifica perda de HEARTBEAT
    if self.last_heartbeat_time is not None:
        elapsed_time = monotonic() - self.last_heartbeat_time

        if elapsed_time > self.heartbeat_timeout:
            self.vehicle_connected = False
            self.info_label.setText("STATUS: Sem comunicação")

            self.last_heartbeat_time = None

            self.telemetry.reset_battery()
            self.battery_widget.reset_battery()
            self.last_sys_status_time = None

    # Verifica desatualização dos dados da bateria
    if self.last_sys_status_time is not None:
        elapsed_time = monotonic() - self.last_sys_status_time

        if elapsed_time > self.sys_status_timeout:
            self.telemetry.reset_battery()
            self.battery_widget.reset_battery()
            self.last_sys_status_time = None

  def stop_telemetry_monitoring(self):
    self.telemetry_timer.stop()

    if self.mavlink_client is not None:
        self.mavlink_client.disconnect()
        self.mavlink_client = None

    self.telemetry.reset_battery()
    self.battery_widget.reset_battery()

    self.last_sys_status_time = None
    self.last_heartbeat_time = None
    self.vehicle_connected = False

    self.info_label.setText("STATUS: Desconectado")

  def setup_menus(self):
    menubar = self.menuBar()
    file_menu = menubar.addMenu("Arquivo")

    create_mission_action = QAction("Criar Missão", self)
    create_mission_action.triggered.connect(self.open_mission_editor_tab)
    file_menu.addAction(create_mission_action)

    save_mission_action = QAction("Salvar Missão", self)
    file_menu.addAction(save_mission_action)

    load_mission_action = QAction("Carregar Missão", self)
    # load_mission_action.triggered.connect(self.load_mission_handler)
    file_menu.addAction(load_mission_action)

    file_menu.addSeparator()

    exit_action = QAction("Sair", self)
    exit_action.triggered.connect(self.close)
    file_menu.addAction(exit_action)

  def init_ui(self):
    self.setWindowTitle("Olhos de Águia - Ground Control Station (GCS)")
    self.resize(1020, 720)
    self.setMinimumSize(800, 600)

    self.central_widget = QWidget()
    self.setCentralWidget(self.central_widget)
    self.main_layout = QVBoxLayout(self.central_widget)
    self.main_layout.setContentsMargins(0, 0, 0, 0)
    self.main_layout.setSpacing(0)

  def setup_upper_text_bar(self):
    self.upper_bar = QWidget()

    self.upper_bar.setStyleSheet("""
        QWidget {border-bottom: 1px solid #1e1f22;}
        QLabel {font-size: 14px; font-weight: bold;}""")

    bar_layout = QHBoxLayout(self.upper_bar)
    bar_layout.setContentsMargins(15, 0, 15, 15)

    self.title_label = QLabel("Ground Control Station (GCS)", self.upper_bar)
    bar_layout.addWidget(self.title_label)

    bar_layout.addSpacing(20)

    self.info_label = QLabel("STATUS: Desconectado", self.upper_bar)
    bar_layout.addWidget(self.info_label)

    bar_layout.addSpacing(20)

    self.battery_widget = BatteryWidget(self.upper_bar)
    bar_layout.addWidget(self.battery_widget)

    bar_layout.addStretch()

    self.main_layout.addWidget(self.upper_bar)

  def setup_tabs(self):
    self.tab_widget = QTabWidget()
    self.tab_widget.setTabsClosable(True)
    self.tab_widget.tabCloseRequested.connect(self.close_tab)
    
    self.main_layout.addWidget(self.tab_widget)

    self.tab_telemetry = self.create_telemetry_tab()
    self.tab_widget.addTab(self.tab_telemetry, "Telemetria")

    self.tab_widget.tabBar().setTabButton(0, QTabBar.ButtonPosition.RightSide, None)

  def open_mission_editor_tab(self):
    editor_widget = MissionEditorTab()
    index = self.tab_widget.addTab(editor_widget, "Nova Missão")
    self.tab_widget.setCurrentIndex(index)

  def close_tab(self, index):
    if index > 0:
      widget_to_close = self.tab_widget.widget(index)
      self.tab_widget.removeTab(index)
      widget_to_close.deleteLater()

  def create_telemetry_tab(self):
    widget = QWidget()
    layout = QVBoxLayout(widget)
    layout.setContentsMargins(15, 15, 15, 15)

    # Painel de conexão
    self.connection_panel = ConnectionPanel(widget)

    # Conexões dos sinais
    self.connection_panel.connect_requested.connect(
        self.start_connection
    )

    self.connection_panel.disconnect_requested.connect(
        self.disconnect_vehicle
    )

    self.connection_panel.simulation_requested.connect(
        self.start_simulation
    )

    layout.addWidget(self.connection_panel)

    # Área de telemetria
    label = QLabel("Dados de Telemetria")
    label.setStyleSheet("font-size: 14px; font-weight: bold;")

    layout.addWidget(label)
    layout.addStretch()

    return widget

  def start_connection(self, port, baud):

    # Impede tentativas simultâneas
    if (
        self.connection_thread is not None
        and self.connection_thread.isRunning()
    ):
        return

    self.connection_panel.set_connecting()

    # Cria a thread
    self.connection_thread = QThread(self)

    # Cria o trabalhador
    self.connection_worker = ConnectionWorker(port, baud)

    # Transfere o trabalhador para a thread
    self.connection_worker.moveToThread(self.connection_thread)

    # Inicia a tentativa quando a thread começar
    self.connection_thread.started.connect(
        self.connection_worker.run
    )

    # Recebe os resultados
    self.connection_worker.connection_succeeded.connect(
        self.on_connection_succeeded
    )

    self.connection_worker.connection_failed.connect(
        self.on_connection_failed
    )

    # Finaliza e libera os objetos
    self.connection_worker.finished.connect(
        self.connection_thread.quit
    )

    self.connection_worker.finished.connect(
        self.connection_worker.deleteLater
    )

    self.connection_thread.finished.connect(
        self.on_connection_thread_finished
    )

    self.connection_thread.finished.connect(
        self.connection_thread.deleteLater
    )

    self.connection_thread.start()

  def on_connection_succeeded(self, mavlink_client):
    if self._closing:
        mavlink_client.disconnect()
        return

    self.mavlink_client = mavlink_client
    self.start_telemetry_monitoring(mavlink_client)
    self.connection_panel.set_connected()
    print("Conexão estabelecida com sucesso!")


  def on_connection_failed(self, error_message):

      self.connection_panel.set_disconnected()

      self.connection_panel.status_label.setText(
          f"STATUS: Falha na conexão"
      )

      print(f"Falha na conexão: {error_message}")


  def on_connection_thread_finished(self):

      self.connection_worker = None
      self.connection_thread = None

  def disconnect_vehicle(self):

      self.stop_telemetry_monitoring()

      self.connection_panel.set_disconnected()

      print("Desconexão solicitada pelo usuário.")
  
  def closeEvent(self, event):
    if (
        self.connection_thread is not None
        and self.connection_thread.isRunning()
    ):
        event.ignore()

        if not self._closing:
            self._closing = True
            self.setEnabled(False)

            self.connection_thread.finished.connect(self.close)

        self.connection_thread.quit()
        return

    self.stop_telemetry_monitoring()
    event.accept()

  def start_simulation(self):

    # Impede iniciar simulação durante outra conexão.
    if (
        self.connection_thread is not None
        and self.connection_thread.isRunning()
    ):
        return

    # Impede iniciar uma segunda conexão.
    if self.mavlink_client is not None:
        return

    client = SimulationClient()

    if client.connect():
        self.start_telemetry_monitoring(client)
        self.connection_panel.set_simulating()

        self.info_label.setText(
            "STATUS: Aguardando telemetria simulada"
        )

        print("Modo de simulação ativado!")

# if __name__ == "__main__":
#   app = QApplication(sys.argv)
#   window = MainWindow()
#   window.show()
#   sys.exit(app.exec())