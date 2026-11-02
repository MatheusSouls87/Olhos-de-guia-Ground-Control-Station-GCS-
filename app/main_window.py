"""
Arquivo: main_window.py
Descrição: Define a janela principal da aplicação.
Responsabilidade: Organizar os painéis, menus e componentes da interface gráfica.
Projeto: Olhos de Águia
"""

import sys
from PySide6.QtCore import QTimer
from communication.mavlink_client import MavlinkClient
from communication.telemetry import Telemetry
from PySide6.QtGui import QAction
from PySide6.QtWidgets import QApplication, QHBoxLayout, QLabel, QMainWindow, QTabWidget, QVBoxLayout, QWidget, QTabBar
from ui.mission_panel import MissionEditorTab
from ui.battery_widget import BatteryWidget

class MainWindow(QMainWindow):

  def __init__(self):
    super().__init__()
    self.init_ui()
    self.setup_menus()
    self.setup_upper_text_bar()
    self.setup_tabs()

    # Comunicação e telemetria
    self.mavlink_client = None
    self.telemetry = Telemetry()

    # Temporizador para leitura periódica das mensagens
    self.telemetry_timer = QTimer(self)
    self.telemetry_timer.setInterval(100)
    self.telemetry_timer.timeout.connect(self.update_telemetry)
  
  def start_telemetry_monitoring(self, mavlink_client):
    self.mavlink_client = mavlink_client
    self.telemetry_timer.start()

  def update_telemetry(self):
    if self.mavlink_client is None:
        return

    # Processa as mensagens disponíveis
    for _ in range(50):
        message = self.mavlink_client.receive_message()

        if message is None:
            break

        if message.get_type() == "SYS_STATUS":
            self.telemetry.process_sys_status(message)

            self.battery_widget.update_battery(
                self.telemetry.battery_percentage,
                self.telemetry.battery_voltage
            )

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

    label = QLabel("Dados de Telemetria")
    label.setStyleSheet("font-size: 14px; font-weight: bold;")

    layout.addWidget(label)
    layout.addStretch()
    return widget

# if __name__ == "__main__":
#   app = QApplication(sys.argv)
#   window = MainWindow()
#   window.show()
#   sys.exit(app.exec())