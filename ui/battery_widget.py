from PySide6.QtWidgets import QFrame, QLabel, QProgressBar, QHBoxLayout, QVBoxLayout

class BatteryWidget(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.setup_ui()

    def setup_ui(self):
        self.setObjectName("battery_widget")

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(8, 5, 8, 5)
        main_layout.setSpacing(4)

        header_layout = QHBoxLayout()

        self.title_label = QLabel("BATERIA")
        self.percentage_label = QLabel("--%")

        header_layout.addWidget(self.title_label)
        header_layout.addStretch()
        header_layout.addWidget(self.percentage_label)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(False)

        self.status_label = QLabel("Aguardando dados")

        main_layout.addLayout(header_layout)
        main_layout.addWidget(self.progress_bar)
        main_layout.addWidget(self.status_label)
    
    def update_battery(self, percentage, voltage=None):
        has_voltage = voltage is not None and voltage >= 0
        voltage_text = f"{voltage / 1000:.2f} V" if has_voltage else None

        if percentage is None or not (0 <= percentage <= 100):
            self.percentage_label.setText("--%")
            self.progress_bar.setValue(0)
            self.status_label.setText(
                f"Sem % • {voltage_text}" if voltage_text else "Carga indisponível"
            )
            return

        percentage = int(percentage)
        self.percentage_label.setText(f"{percentage}%")
        self.progress_bar.setValue(percentage)

        if percentage <= 15:
            status = "Bateria crítica"
        elif percentage <= 30:
            status = "Bateria baixa"
        else:
            status = "Bateria normal"

        if voltage_text:
            self.status_label.setText(f"{status} • {voltage_text}")
        else:
            self.status_label.setText(status)

    def reset_battery(self):
        self.percentage_label.setText("--%")
        self.progress_bar.setValue(0)
        self.status_label.setText("Carga indisponível")