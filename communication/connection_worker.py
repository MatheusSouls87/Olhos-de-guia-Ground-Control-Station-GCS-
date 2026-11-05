from PySide6.QtCore import QObject, Signal
from communication.mavlink_client import MavlinkClient

class ConnectionWorker(QObject):

    connection_succeeded = Signal(object)
    connection_failed = Signal(str)
    finished = Signal()

    def __init__(self, port, baud):
        super().__init__()

        self.port = port
        self.baud = baud

    def run(self):
        client = MavlinkClient(
            port=self.port,
            baud=self.baud
        )

        try:
            connected = client.connect(timeout=10)

            if connected:
                self.connection_succeeded.emit(client)
            else:
                self.connection_failed.emit(
                    "Não foi possível estabelecer a conexão MAVLink."
                )

        except Exception as error:
            client.disconnect()
            self.connection_failed.emit(str(error))

        finally:
            self.finished.emit()
