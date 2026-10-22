"""
Arquivo: main.py
Descrição: Ponto de entrada da aplicação Olhos de Águia.
Responsabilidade: Inicializar a aplicação gráfica e abrir a janela principal.
Projeto: Olhos de Águia
"""

from qt_library import *
from app.main_window import MainWindow

if __name__ == "__main__":
    app = QApplication(sys.argv)
    main_window = MainWindow()
    main_window.show()
    sys.exit(app.exec())
