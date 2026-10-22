"""
Arquivo: main_window.py
Descrição: Define a janela principal da aplicação.
Responsabilidade: Organizar os painéis, menus e componentes da interface gráfica.
Projeto: Olhos de Águia
"""

from qt_library import *

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Olhos de Águia - Ground Control Station (GCS)")
        self.setMaximumSize(1020, 720)
        self.setMinimumSize(800, 600)

