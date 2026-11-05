from communication.simulation_client import SimulationClient


def test_simulation_client():
    client = SimulationClient()

    assert client.connect() is True

    heartbeat_received = False
    sys_status_received = False

    for _ in range(10):
        message = client.receive_message()

        if message.get_type() == "HEARTBEAT":
            heartbeat_received = True

        elif message.get_type() == "SYS_STATUS":
            sys_status_received = True

            assert message.battery_remaining == 85
            assert message.voltage_battery == 16800
            assert message.current_battery == 1200

    assert heartbeat_received
    assert sys_status_received

    client.disconnect()

    assert client.receive_message() is None

    print("Teste do cliente de simulação: OK")


if __name__ == "__main__":
    test_simulation_client()
    print("\nTodos os testes passaram!")
