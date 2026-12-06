"""Organiza e normaliza os dados recebidos do autopiloto via MAVLink."""


class Telemetry:
    def __init__(self):
        self.reset()

    def reset(self):
        self.battery_percentage = None
        self.battery_voltage = None  # mV
        self.battery_current = None  # cA
        self.battery_message_received = False
        self.gps_fix_type = None
        self.satellites_visible = None
        self.latitude = None
        self.longitude = None
        self.altitude = None  # m, altitude relativa quando disponível
        self.ground_speed = None  # m/s
        self.vertical_speed = None  # m/s
        self.flight_mode = None
        self.armed = None

    def process_sys_status(self, message):
        self.battery_message_received = True

        percentage = getattr(message, "battery_remaining", None)

        if percentage is not None and 0 <= percentage <= 100:
            self.battery_percentage = percentage

        # Tensão em milivolts
        voltage = getattr(message, "voltage_battery", None)

        if voltage is not None and voltage not in (-1, 65535) and voltage >= 0:
            self.battery_voltage = voltage

        #Corrente em centiamperes
        current = getattr(message, "current_battery", None)

        if current is not None and current >= 0:
            self.battery_current = current

    def process_battery_status(self, message):
        self.battery_message_received = True

        percentage = getattr(message, "battery_remaining", None)
        if percentage is not None and 0 <= percentage <= 100:
            self.battery_percentage = percentage

        # Soma das tensões individuais válidas das células (mV)
        voltages = getattr(message, "voltages", None)
        if voltages:
            valid_voltages = [
                v for v in voltages
                if v is not None and v > 0 and v != 65535
            ]
            if valid_voltages:
                self.battery_voltage = sum(valid_voltages)

        # Corrente em centiamperes (-1 = indisponível)
        current = getattr(message, "current_battery", None)
        if current is not None and current != -1:
            self.battery_current = current

    def process_gps_raw_int(self, message):
        self.gps_fix_type = getattr(message, "fix_type", None)
        self.satellites_visible = getattr(message, "satellites_visible", None)

    def process_global_position_int(self, message):
        lat = getattr(message, "lat", None)
        lon = getattr(message, "lon", None)
        if lat is not None and lon is not None:
            self.latitude = lat / 1e7
            self.longitude = lon / 1e7
        relative_alt = getattr(message, "relative_alt", None)
        altitude = relative_alt if relative_alt is not None else getattr(message, "alt", None)
        if altitude is not None:
            self.altitude = altitude / 1000
        vx = getattr(message, "vx", None)
        vy = getattr(message, "vy", None)
        vz = getattr(message, "vz", None)
        if vx is not None and vy is not None:
            self.ground_speed = ((vx ** 2 + vy ** 2) ** 0.5) / 100
        if vz is not None:
            self.vertical_speed = vz / 100

    def process_heartbeat(self, message):
        base_mode = getattr(message, "base_mode", None)
        if base_mode is not None:
            try:
                from pymavlink import mavutil
                self.armed = bool(base_mode & mavutil.mavlink.MAV_MODE_FLAG_SAFETY_ARMED)
            except (ImportError, AttributeError):
                self.armed = None
        custom_mode = getattr(message, "custom_mode", None)
        self.flight_mode = str(custom_mode) if custom_mode is not None else None

    def reset_battery(self):
        self.battery_percentage = None
        self.battery_voltage = None
        self.battery_current = None
        self.battery_message_received = None
