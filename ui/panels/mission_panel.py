"""
Arquivo: mission_panel.py
Descrição: Painel de planejamento de missões.
Responsabilidade: Exibir o painel de waypoints ou o modelo de missão com base na escolha do usuário.
Projeto: Olhos de Águia
"""

from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton
from ui.map_widget import MapVisualization
from mission.mission_model import MissionModel

class MissionEditorTab(QWidget):
    def __init__(self, mission_type="waypoints", parent=None):
        super().__init__(parent)
        self.mission_type = mission_type
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # Load layout based on mission type
        if self.mission_type == "waypoints":
            main_layout.addWidget(self.create_waypoint_layout())
        else:
            # Use the imported modular widget class
            self.model_widget = MissionModel()
            main_layout.addWidget(self.model_widget)

    def create_waypoint_layout(self):
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(15, 15, 15, 15)

        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 0, 0)

        editor_label = QLabel("Missão por Waypoints")
        editor_label.setStyleSheet("font-size: 14px; font-weight: bold;")
        left_layout.addWidget(editor_label)

        self.add_waypoint_btn = QPushButton(text="Adicionar Waypoint")
        self.add_waypoint_btn.setFixedSize(220, 40)
        self.add_waypoint_btn.clicked.connect(self.on_add_waypoint_clicked)
        left_layout.addWidget(self.add_waypoint_btn)

        self.remove_waypoint_btn = QPushButton(text="Remover Waypoint")
        self.remove_waypoint_btn.setFixedSize(220, 40)
        self.remove_waypoint_btn.clicked.connect(self.on_remove_waypoint_clicked)
        left_layout.addWidget(self.remove_waypoint_btn)

        left_layout.addStretch()
        layout.addWidget(left_panel, 1)

        self.map_visualization = MapVisualization()
        layout.addWidget(self.map_visualization, 3)

        return widget

    def on_add_waypoint_clicked(self):
        if hasattr(self, 'map_visualization'):
            self.map_visualization.add_waypoint()

    def on_remove_waypoint_clicked(self):
        if hasattr(self, 'map_visualization'):
            self.map_visualization.remove_waypoint()

    def get_mission_data(self):
        """Returns the complete mission data."""

        if self.mission_type == "model":
            return {
                "mission_type": "model",
                "commands": self.model_widget.get_mission_data(),
                "waypoints": [],
            }

        elif self.mission_type == "waypoints":
            return {
                "mission_type": "waypoints",
                "commands": [],
                "waypoints": self.map_visualization.get_mission_data(),
            }

        raise ValueError(
            f"Tipo de missão inválido: {self.mission_type}"
        )

    def load_mission_data(self, mission_data):
        """Loads mission data into the appropriate editor."""

        if mission_data.get("mission_type") != self.mission_type:
            raise ValueError("Tipo de missão incompatível.")

        if self.mission_type == "model":
            self.model_widget.load_mission_data(
                mission_data.get("commands", [])
            )

        elif self.mission_type == "waypoints":
            self.map_visualization.load_mission_data(
                mission_data.get("waypoints", [])
            )