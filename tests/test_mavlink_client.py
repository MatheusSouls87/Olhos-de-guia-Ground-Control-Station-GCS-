from communication.mavlink_client import MavlinkClient

def main():
    client = MavlinkClient(port="COM9", baud=115200)

    print("Iniciando teste MAVLink...\n")

    if client.connect():
        print("\nTeste de conexão concluída...")

        print("Sistema:", client.target_system)
        print("Componente:", client.target_component)

        client.disconnect()

    else:
        print("\nNão foi possível estabelecer conexão.")

if __name__ == "__main__":
    main()