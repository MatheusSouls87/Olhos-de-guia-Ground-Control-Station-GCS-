
"""
Arquivo: mission_model.py
Descrição: Define a estrutura de dados de uma missão.
Responsabilidade: Representar os pontos de passagem, comandos e parâmetros de voo.
Projeto: Olhos de Águia
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QComboBox, QDoubleSpinBox, QPushButton, QScrollArea
)
from PySide6.QtCore import Qt


COMMAND_SPECS = [
    {"id": "takeoff", "label": "Decolar", "unit": "", "min": 0.0, "max": 0.0, "default": 0.0, "step": 0.0, "has_value": False},
    {"id": "climb", "label": "Subir (Altitude)", "unit": "m", "min": 0.5, "max": 120.0, "default": 5.0, "step": 0.5, "has_value": True},
    {"id": "descend", "label": "Descer (Altitude)", "unit": "m", "min": 0.5, "max": 120.0, "default": 3.0, "step": 0.5, "has_value": True},
    {"id": "forward", "label": "Avançar", "unit": "m", "min": 0.5, "max": 500.0, "default": 10.0, "step": 1.0, "has_value": True},
    {"id": "backward", "label": "Recuar", "unit": "m", "min": 0.5, "max": 500.0, "default": 5.0, "step": 1.0, "has_value": True},
    {"id": "strafe_right", "label": "Deslocar à direita", "unit": "m", "min": 0.5, "max": 500.0, "default": 5.0, "step": 1.0, "has_value": True},
    {"id": "strafe_left", "label": "Deslocar à esquerda", "unit": "m", "min": 0.5, "max": 500.0, "default": 5.0, "step": 1.0, "has_value": True},
    {"id": "yaw_right", "label": "Girar horário (Yaw)", "unit": "°", "min": 1.0, "max": 360.0, "default": 90.0, "step": 5.0, "has_value": True},
    {"id": "yaw_left", "label": "Girar anti-horário (Yaw)", "unit": "°", "min": 1.0, "max": 360.0, "default": 90.0, "step": 5.0, "has_value": True},
    {"id": "hover", "label": "Pairar / Aguardar", "unit": "s", "min": 0.5, "max": 300.0, "default": 3.0, "step": 0.5, "has_value": True},
    {"id": "land", "label": "Pousar", "unit": "", "min": 0.0, "max": 0.0, "default": 0.0, "step": 0.0, "has_value": False},
]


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

        desc = QLabel("Crie e ordene a sequência de comandos de voo da missão.")
        main_layout.addWidget(desc)

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)

        self.container_widget = QWidget()
        self.commands_layout = QVBoxLayout(self.container_widget)
        self.commands_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        self.scroll_area.setWidget(self.container_widget)
        main_layout.addWidget(self.scroll_area)

        self.command_rows = []

        self.add_command_row()

        add_btn = QPushButton("+ Adicionar Comando")
        add_btn.clicked.connect(self.add_command_row)
        main_layout.addWidget(add_btn)

    def add_command_row(self):
        row_widget = QWidget()
        row_layout = QHBoxLayout(row_widget)
        row_layout.setContentsMargins(0, 0, 0, 0)

        action_combo = QComboBox()
        for spec in COMMAND_SPECS:
            action_combo.addItem(spec["label"], userData=spec)
        row_layout.addWidget(action_combo)

        value_spinbox = QDoubleSpinBox()
        value_spinbox.setDecimals(1)
        row_layout.addWidget(value_spinbox)

        unit_label = QLabel("")
        unit_label.setFixedWidth(24)
        row_layout.addWidget(unit_label)

        delete_btn = QPushButton("🗑️")
        delete_btn.setFixedWidth(40)
        delete_btn.clicked.connect(lambda: self.remove_command_row(row_widget))
        row_layout.addWidget(delete_btn)

        row_data = {
            "widget": row_widget,
            "combo": action_combo,
            "spinbox": value_spinbox,
            "unit_label": unit_label,
        }

        action_combo.currentIndexChanged.connect(
            lambda idx, data=row_data: self._sync_row_to_command(data, idx)
        )
        self._sync_row_to_command(row_data, action_combo.currentIndex())

        self.commands_layout.addWidget(row_widget)
        self.command_rows.append(row_data)

    def _sync_row_to_command(self, row_data, index):
        spec = row_data["combo"].itemData(index)
        spinbox = row_data["spinbox"]
        unit_label = row_data["unit_label"]

        if not spec["has_value"]:
            spinbox.setVisible(False)
            spinbox.setValue(0.0)
            unit_label.setText("")
            return

        spinbox.setVisible(True)
        spinbox.setRange(spec["min"], spec["max"])
        spinbox.setSingleStep(spec["step"])
        spinbox.setValue(spec["default"])
        unit_label.setText(spec["unit"])

    def remove_command_row(self, row_widget):
        if len(self.command_rows) <= 1:
            return

        self.command_rows = [
            r for r in self.command_rows
            if r["widget"] != row_widget
        ]

        self.commands_layout.removeWidget(row_widget)
        row_widget.deleteLater()

    def get_mission_data(self):
        """Extrai a sequência estruturada de comandos para salvar ou executar."""
        sequence = []

        for row in self.command_rows:
            spec = row["combo"].currentData()

            sequence.append({
                "command": spec["id"],
                "label": spec["label"],
                "value": row["spinbox"].value() if spec["has_value"] else None,
                "unit": spec["unit"],
            })

        return sequence

    def clear_command_rows(self):
        for row in self.command_rows:
            self.commands_layout.removeWidget(row["widget"])
            row["widget"].deleteLater()

        self.command_rows.clear()

    def load_mission_data(self, mission_data):
        """Restaura uma sequência de comandos na interface."""

        if isinstance(mission_data, dict):
            sequence = mission_data.get("commands", [])
        else:
            sequence = mission_data

        if not isinstance(sequence, list):
            raise ValueError("A sequência de comandos deve ser uma lista.")

        valid_commands = {
            spec["id"]: spec
            for spec in COMMAND_SPECS
        }

        for item in sequence:
            if not isinstance(item, dict):
                raise ValueError("Cada comando deve ser um objeto.")

            command_id = item.get("command")

            if command_id not in valid_commands:
                raise ValueError(
                    f"Comando desconhecido: {command_id!r}"
                )

            spec = valid_commands[command_id]
            value = item.get("value")

            if spec["has_value"] and value is not None:
                try:
                    value = float(value)
                except (ValueError, TypeError):
                    raise ValueError(
                        f"Valor inválido para o comando {command_id!r}."
                    )

                if not spec["min"] <= value <= spec["max"]:
                    raise ValueError(
                        f"Valor fora do intervalo permitido para {command_id!r}."
                    )

        self.clear_command_rows()

        if not sequence:
            self.add_command_row()
            return

        for item in sequence:
            self.add_command_row()

            row = self.command_rows[-1]
            combo = row["combo"]

            for idx in range(combo.count()):
                spec = combo.itemData(idx)

                if spec["id"] == item["command"]:
                    combo.setCurrentIndex(idx)

                    if spec["has_value"] and item.get("value") is not None:
                        row["spinbox"].setValue(float(item["value"]))

                    break