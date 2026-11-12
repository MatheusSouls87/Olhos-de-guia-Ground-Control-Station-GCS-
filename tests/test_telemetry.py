from types import SimpleNamespace

from communication.telemetry import Telemetry


telemetry = Telemetry()

# Simulação de uma mensagem SYS_STATUS
message = SimpleNamespace(
    battery_remaining=85,
    voltage_battery=16800,
    current_battery=125
)

telemetry.process_sys_status(message)

print("Percentual:", telemetry.battery_percentage)
print("Tensão:", telemetry.battery_voltage)
print("Corrente:", telemetry.battery_current)

# Teste de mensagem recebida sem dados válidos
message_unknown = SimpleNamespace(
    battery_remaining=-1,
    voltage_battery=65535,
    current_battery=-1
)

telemetry.reset()
telemetry.process_sys_status(message_unknown)

print("\n--- Diagnóstico da bateria ---")
print("Mensagem recebida:", telemetry.battery_message_received)
print("Percentual:", telemetry.battery_percentage)
print("Tensão:", telemetry.battery_voltage)
print("Corrent:", telemetry.battery_current)