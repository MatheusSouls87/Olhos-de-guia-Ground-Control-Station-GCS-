"""
Arquivo: mission_panel.py
Descrição: Painel de planejamento de missões.
Responsabilidade: Permitir visualizar, adicionar, editar e remover pontos da missão.
Projeto: Olhos de Águia
"""

from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel

class MissionEditorTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()

    def init_ui(self):
        editor_layout = QVBoxLayout(self)
        editor_layout.setContentsMargins(15, 15, 15, 15)

        editor_label = QLabel("Nova Missão")
        editor_label.setStyleSheet("font-size: 14px; font-weight: bold;")
        editor_layout.addWidget(editor_label)
        
        editor_layout.addStretch()