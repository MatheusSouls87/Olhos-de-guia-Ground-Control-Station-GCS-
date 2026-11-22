"""
Arquivo: mission_model.py
Descrição: Define a estrutura de dados de uma missão.
Responsabilidade: Representar os pontos de passagem, coordenadas e altitudes.
Projeto: Olhos de Águia
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QComboBox, QDoubleSpinBox, QPushButton, QScrollArea
)
from PySide6.QtCore import Qt

class MissionModel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(15, 15, 15, 15)

        title = QLabel("Configuração de Modelo de Missão")
        title.setStyleSheet("font-size: 14px; font-weight: bold;")
        main_layout.addWidget(title)

        desc = QLabel("Crie e ordene a sequência de comandos da sua missão.")
        main_layout.addWidget(desc)

        # Scroll Area for Dynamic Rows
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        
        self.container_widget = QWidget()
        self.commands_layout = QVBoxLayout(self.container_widget)
        self.commands_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        self.scroll_area.setWidget(self.container_widget)
        main_layout.addWidget(self.scroll_area)

        # List to track all added command rows
        self.command_rows = []

        # Add the first command row by default
        self.add_command_row()

        # Button to add more commands
        add_btn = QPushButton("+ Adicionar Comando")
        add_btn.clicked.connect(self.add_command_row)
        main_layout.addWidget(add_btn)

    def add_command_row(self):
        row_widget = QWidget()
        row_layout = QHBoxLayout(row_widget)
        row_layout.setContentsMargins(0, 0, 0, 0)

        # 1. Dropdown for action
        action_combo = QComboBox()
        action_combo.addItems(["Mover para frente", "Mover para trás", "Virar à direita", "Virar à esquerda"])
        row_layout.addWidget(action_combo)

        # 2. Number input field (meters)
        distance_spinbox = QDoubleSpinBox()
        distance_spinbox.setRange(0.0, 100.0)
        distance_spinbox.setValue(1.0)
        distance_spinbox.setSingleStep(0.5)
        row_layout.addWidget(distance_spinbox)

        unit_label = QLabel("metros")
        row_layout.addWidget(unit_label)

        # 3. Delete button for this row
        delete_btn = QPushButton("🗑️")
        delete_btn.setFixedWidth(40)
        delete_btn.clicked.connect(lambda: self.remove_command_row(row_widget))
        row_layout.addWidget(delete_btn)

        # Add row to container layout
        self.commands_layout.addWidget(row_widget)
        
        # Keep track of widgets in this row
        self.command_rows.append({
            "widget": row_widget,
            "combo": action_combo,
            "spinbox": distance_spinbox
        })

    def remove_command_row(self, row_widget):
        if len(self.command_rows) <= 1:
            return

        self.command_rows = [r for r in self.command_rows if r["widget"] != row_widget]
        self.commands_layout.removeWidget(row_widget)
        row_widget.deleteLater()

    def get_mission_data(self):
        """Method to extract all steps when saving or running the mission."""
        sequence = []
        for row in self.command_rows:
            sequence.append({
                "action": row["combo"].currentText(),
                "distance": row["spinbox"].value()
            })
        return sequence