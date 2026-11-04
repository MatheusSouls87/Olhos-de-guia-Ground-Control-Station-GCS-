"""
Arquivo: telemetry.py
Descrição: Organiza os dados de telemetria recebidos do veículo.
Responsabilidade: Disponibilizar informações como posição, altitude e estado do veículo.
Projeto: Olhos de Águia
"""

class Telemetry:
    def __init__(self):
        self.battery_percentage = None
        self.battery_voltage = None
        self.battery_current = None

    def process_sys_status(self, message):
        percentage = message.battery_remaining

        if percentage is not None and 0 <= percentage <= 100:
            self.battery_percentage = percentage
        else:
            self.battery_percentage = None

        # Tensão da bateria em milivolts
        voltage = message.voltage_battery

        if voltage is not None and voltage >= 0:
            self.battery_voltage = voltage
        else:
            self.battery_voltage = None

        # Corrente da bateria em centiamperes
        current = message.current_battery

        if current is not None and current >= 0:
            self.battery_current = current
        else:
            self.battery_current = None

    def reset_battery(self):
        self.battery_percentage = None
        self.battery_voltage = None
        self.battery_current = None