"""
Arquivo: mission_panel.py
Descrição: Painel de planejamento de missões.
Responsabilidade: Permitir visualizar, adicionar, editar e remover pontos da missão.
Projeto: Olhos de Águia
"""

from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QHBoxLayout, QPushButton
from ui.map_widget import MapVisualization

class MissionEditorTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()

    def init_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(15, 15, 15, 15)

        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 0, 0)
        
        editor_label = QLabel("PLANEJAMENTO DE MISSÃO")
        editor_label.setObjectName("sectionTitle")
        left_layout.addWidget(editor_label)
        
        self.add_waypoint_btn = QPushButton(text="Adicionar Waypoint")
        self.add_waypoint_btn.setObjectName("primaryButton")
        self.add_waypoint_btn.setFixedSize(220, 40)
        self.add_waypoint_btn.clicked.connect(self.on_add_waypoint_clicked)
        left_layout.addWidget(self.add_waypoint_btn)

        self.remove_waypoint_btn = QPushButton(text="Remover Waypoint")
        self.remove_waypoint_btn.setObjectName("dangerButton")
        self.remove_waypoint_btn.setFixedSize(220, 40)
        self.remove_waypoint_btn.clicked.connect(self.on_remove_waypoint_clicked)
        left_layout.addWidget(self.remove_waypoint_btn)

        left_layout.addStretch()

        main_layout.addWidget(left_panel, 1)

        self.map_visualization = MapVisualization()
        
        main_layout.addWidget(self.map_visualization, 3)

    def on_add_waypoint_clicked(self):
        self.map_visualization.add_waypoint()

    def on_remove_waypoint_clicked(self):
        self.map_visualization.remove_waypoint()