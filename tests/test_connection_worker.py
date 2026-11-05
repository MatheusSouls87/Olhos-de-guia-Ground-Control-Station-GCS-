from unittest.mock import patch
from communication.connection_worker import ConnectionWorker

class FakeMavlinkClient:

    def __init__(self, port, baud):
        self.port = port
        self.baud = baud
        self.disconnected = False

    def connect(self, timeout=10):
        return True

    def disconnect(self):
        self.disconnected = True


def test_connection_success():

    with patch(
        "communication.connection_worker.MavlinkClient",
        FakeMavlinkClient
    ):

        worker = ConnectionWorker("COM3", 115200)

        results = []
        errors = []
        finished = []

        worker.connection_succeeded.connect(results.append)
        worker.connection_failed.connect(errors.append)
        worker.finished.connect(lambda: finished.append(True))

        worker.run()

        assert len(results) == 1
        assert isinstance(results[0], FakeMavlinkClient)
        assert errors == []
        assert finished == [True]

        print("Teste de conexão bem-sucedida: OK")


def test_connection_failure():

    class FailedMavlinkClient(FakeMavlinkClient):

        def connect(self, timeout=10):
            return False

    with patch(
        "communication.connection_worker.MavlinkClient",
        FailedMavlinkClient
    ):

        worker = ConnectionWorker("COM3", 115200)

        results = []
        errors = []
        finished = []

        worker.connection_succeeded.connect(results.append)
        worker.connection_failed.connect(errors.append)
        worker.finished.connect(lambda: finished.append(True))

        worker.run()

        assert results == []
        assert len(errors) == 1
        assert finished == [True]

        print("Teste de falha na conexão: OK")


if __name__ == "__main__":
    test_connection_success()
    test_connection_failure()

    print("\nTodos os testes passaram!")
