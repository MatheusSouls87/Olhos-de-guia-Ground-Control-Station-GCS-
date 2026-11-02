import sys

from PySide6.QtWidgets import QApplication, QWidget, QVBoxLayout
from ui.battery_widget import BatteryWidget


app = QApplication(sys.argv)

window = QWidget()
window.setWindowTitle("Teste do Indicador de Bateria")
window.resize(350, 180)

layout = QVBoxLayout(window)

battery = BatteryWidget()
layout.addWidget(battery)

#simulação
battery.update_battery(25, 15500)

window.show()

sys.exit(app.exec())