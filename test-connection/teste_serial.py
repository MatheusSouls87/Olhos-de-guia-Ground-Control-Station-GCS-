import serial
import time

print("Abrindo COM9...")

try:
    conexao = serial.Serial(
        port="COM9",
        baudrate=115200,
        timeout=2
    )

    print("Porta aberta!")
    print("Aguardando dados por 10 segundos...")

    inicio = time.time()

    while time.time() - inicio < 10:
        dados = conexao.read(256)

        if dados:
            print("Dados recebidos:", dados)

    conexao.close()
    print("Teste finalizado.")

except Exception as erro:
    print("Erro:", erro)