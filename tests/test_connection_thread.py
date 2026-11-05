from PySide6.QtCore import QCoreApplication, QThread, QTimer

from communication.connection_worker import ConnectionWorker
from unittest.mock import patch


class FakeMavlinkClient:
    def __init__(self, port, baud):
        self.port = port
        self.baud = baud

    def connect(self, timeout=10):
        return True

    def disconnect(self):
        pass


def test_connection_thread():
    app = QCoreApplication.instance() or QCoreApplication([])

    results = []
    errors = []

    thread = QThread()
    worker = ConnectionWorker("COM3", 115200)

    worker.moveToThread(thread)

    worker.connection_succeeded.connect(results.append)
    worker.connection_failed.connect(errors.append)

    thread.started.connect(worker.run)
    worker.finished.connect(thread.quit)
    worker.finished.connect(worker.deleteLater)
    thread.finished.connect(app.quit)

    # Evita que o teste fique aguardando indefinidamente.
    QTimer.singleShot(15000, app.quit)

    thread.start()
    app.exec()

    if thread.isRunning():
        thread.quit()
        thread.wait()

    assert len(results) == 1
    assert errors == []

    print("Teste de execução em QThread: OK")


if __name__ == "__main__":
    with patch(
        "communication.connection_worker.MavlinkClient",
        FakeMavlinkClient
    ):
        test_connection_thread()

    print("\nTodos os testes passaram!")