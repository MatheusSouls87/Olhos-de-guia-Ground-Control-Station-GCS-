from pymavlink import mavutil
import time

porta = "COM9"

print(f"Conectando em {porta}...")

conexao = mavutil.mavlink_connection(
    porta,
    baud=115200
)

heartbeat = conexao.wait_heartbeat(timeout=10)

if heartbeat is None:
    print("Nenhum HEARTBEAT recebido.")
else:
    print("HEARTBEAT recebido!")
    print("Sistema:", heartbeat.get_srcSystem())
    print("Componente:", heartbeat.get_srcComponent())

    print("\nMonitorando mensagens por 15 segundos...\n")

    inicio = time.time()

    while time.time() - inicio < 15:
        mensagem = conexao.recv_match(
            blocking=True,
            timeout=2
        )

        if mensagem is not None:
            print(
                mensagem.get_type(),
                "Sistema:", mensagem.get_srcSystem(),
                "Componente:", mensagem.get_srcComponent()
            )

conexao.close()