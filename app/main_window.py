"""
Arquivo: main_window.py
Descrição: Define a janela principal da aplicação.
Responsabilidade: Organizar os painéis, menus e componentes da interface
e conectar os sinais entre os componentes.
Projeto: Olhos de Águia
"""

from PySide6.QtGui import QAction
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QTabBar,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from ui.battery_widget import BatteryWidget
from ui.panels.connection_panel import ConnectionPanel
from ui.panels.mission_panel import MissionEditorTab
from ui.panels.telemetry_panel import TelemetryPanel


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self._closing = False

        self.init_ui()
        self.setup_window_menus()
        self.setup_title_bar()
        self.setup_navigation_tabs()
        self.connect_components()

    def init_ui(self):
        self.setWindowTitle("Olhos de Águia - Ground Control Station (GCS)")
        self.resize(1020, 720)
        self.setMinimumSize(800, 600)

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)

        self.main_layout = QVBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)

    def setup_window_menus(self):
        menubar = self.menuBar()
        file_menu = menubar.addMenu("Arquivo")

        create_mission_action = QAction("Criar Missão", self)
        save_mission_action = QAction("Salvar Missão", self)
        load_mission_action = QAction("Carregar Missão", self)
        exit_action = QAction("Sair", self)

        create_mission_action.triggered.connect(self.action_open_mission_tab)
        exit_action.triggered.connect(self.close)

        file_menu.addAction(create_mission_action)
        file_menu.addAction(save_mission_action)
        file_menu.addAction(load_mission_action)
        file_menu.addSeparator()
        file_menu.addAction(exit_action)

    def setup_title_bar(self):
        self.upper_bar = QWidget(self)
        self.upper_bar.setObjectName("upperBar")

        bar_layout = QHBoxLayout(self.upper_bar)
        bar_layout.setContentsMargins(15, 0, 15, 15)
        bar_layout.setSpacing(20)

        self.title_label = QLabel("GROUND CONTROL STATION")
        self.title_label.setObjectName("appTitle")

        self.status_label = QLabel("STATUS: Desconectado")
        self.status_label.setObjectName("statusLabel")
        self.status_label.setProperty("state", "disconnected")

        self.battery_widget = BatteryWidget()

        bar_layout.addWidget(self.title_label)
        bar_layout.addWidget(self.status_label)
        bar_layout.addStretch()
        bar_layout.addWidget(self.battery_widget)

        self.main_layout.addWidget(self.upper_bar)

    def _set_status_state(self, state):
        self.status_label.setProperty("state", state)
        self.status_label.style().unpolish(self.status_label)
        self.status_label.style().polish(self.status_label)
        self.status_label.update()

    def _on_telemetry_status_changed(self, text):
        if self.status_label.property("state") == "simulation":
            return
        self.status_label.setText(text)

    def setup_navigation_tabs(self):
        self.tab_widget = QTabWidget()
        self.tab_widget.setTabsClosable(True)
        self.tab_widget.tabCloseRequested.connect(self.action_close_tab)

        self.main_layout.addWidget(self.tab_widget)

        self.tab_telemetry = self.create_telemetry_tab()
        self.tab_widget.addTab(self.tab_telemetry, "Telemetria")
        self.tab_widget.tabBar().setTabButton(0, QTabBar.ButtonPosition.RightSide, None)

    def create_telemetry_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(15, 15, 15, 15)

        self.connection_panel = ConnectionPanel(widget)
        layout.addWidget(self.connection_panel, 0)

        self.telemetry_panel = TelemetryPanel(widget)
        layout.addWidget(self.telemetry_panel, 1)

        return widget

    def action_open_mission_tab(self):
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle("Criar Nova Missão")
        msg_box.setText("Selecione um tipo de missão:")

        btn_waypoints = msg_box.addButton("Missão com Waypoints", QMessageBox.AcceptRole)
        btn_waypoints.setToolTip("Define uma rota pré-definida por meio de pontos geográficos para automatizar uma missão")

        btn_model = msg_box.addButton("Modelo de Missão", QMessageBox.AcceptRole)
        btn_model.setToolTip("Cria uma missão utilizando um template e comandos pré-definidos.")

        btn_cancel = msg_box.addButton("Cancelar", QMessageBox.RejectRole)


        msg_box.exec()

        if msg_box.clickedButton() == btn_cancel:
            return

        mission_type = "waypoints" if msg_box.clickedButton() == btn_waypoints else "model"

        editor_widget = MissionEditorTab(mission_type=mission_type)
        tab_title = "Missão - Waypoints" if mission_type == "waypoints" else "Missão - Modelo"

        index = self.tab_widget.addTab(editor_widget, tab_title)
        self.tab_widget.setCurrentIndex(index)

    def action_close_tab(self, index):
        if index > 0:
            widget_to_close = self.tab_widget.widget(index)
            self.tab_widget.removeTab(index)
            widget_to_close.deleteLater()

    def connect_components(self):
        self.connection_panel.disconnect_requested.connect(
            self.disconnect_vehicle
        )
        self.connection_panel.client_ready.connect(
            self.on_client_ready
        )
        self.connection_panel.connection_status_changed.connect(
            self.status_label.setText
        )
        self.connection_panel.connection_state_changed.connect(
            self._set_status_state
        )
        self.connection_panel.connection_failed.connect(
            self.on_connection_failed
        )
        self.connection_panel.shutdown_ready.connect(
            self.close
        )
        self.telemetry_panel.status_changed.connect(
            self._on_telemetry_status_changed
        )
        self.telemetry_panel.battery_updated.connect(
            self.battery_widget.update_battery
        )
        self.telemetry_panel.battery_reset.connect(
            self.battery_widget.reset_battery
        )

    def on_client_ready(self, mavlink_client):
        self.telemetry_panel.start_monitoring(mavlink_client)

    def disconnect_vehicle(self):
        self.telemetry_panel.stop_monitoring()
        self.connection_panel.disconnect_vehicle()
        self.status_label.setText("STATUS: Desconectado")
        self._set_status_state("disconnected")

    def on_connection_failed(self, error_message):
        print(f"Falha na conexão: {error_message}")

    def closeEvent(self, event):
        if self._closing:
            if self.connection_panel.is_connection_running():
                event.ignore()
            else:
                event.accept()
            return

        self._closing = True
        self.telemetry_panel.stop_monitoring()

        if not self.connection_panel.prepare_shutdown():
            event.ignore()
            return

        event.accept()