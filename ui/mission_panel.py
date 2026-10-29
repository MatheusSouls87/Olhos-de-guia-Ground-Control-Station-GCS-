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
        
        editor_label = QLabel("Nova Missão")
        editor_label.setStyleSheet("font-size: 14px; font-weight: bold;")
        left_layout.addWidget(editor_label)
        
        removerWaypointBtn = QPushButton(text="Adicionar Waypoint")
        removerWaypointBtn.setFixedSize(220, 40)
        left_layout.addWidget(removerWaypointBtn)

        removerWaypointBtn = QPushButton(text="Remover Waypoint")
        removerWaypointBtn.setFixedSize(220, 40)
        left_layout.addWidget(removerWaypointBtn)
        
        left_layout.addStretch()

        main_layout.addWidget(left_panel, 1)

        self.map_visualization = MapVisualization()
        main_layout.addWidget(self.map_visualization, 3)