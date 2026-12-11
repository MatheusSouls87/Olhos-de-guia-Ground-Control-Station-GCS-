# Olhos de Águia GCS

Aplicação desktop em Python para preparar e acompanhar missões de um drone, comunicando-se por MAVLink com um piloto automático ArduCopter (Pixhawk).

Projeto da disciplina de Robótica Inclusiva da Universidade Católica de Pernambuco (UNICAP), em parceria com o 5º Centro de Telemática de Área (5º CTA) do Exército Brasileiro.

## Funcionalidades

**Implementadas**
- **Painel de telemetria:** conexão serial com o drone e exibição de estado do veículo, GPS, posição, altitude relativa, velocidade, bateria e log de eventos MAVLink.
- **Modelo de missão:** montagem de uma sequência de comandos de voo (decolar, subir, pairar, girar, avançar, pousar).
- **Missão por waypoints:** mapa incorporado à aplicação para adicionar e remover waypoints e visualizar a rota.

## Tecnologias

Python · PySide6 · pymavlink · pyserial · ArduCopter 4.6.3 · Pixhawk

Plataforma de voo: frame F450, motores A2212 1000KV, ESCs de 40 A e bateria LiPo 3S 2200 mAh 30C.

## Como executar

```bash
git clone https://github.com/MatheusSouls87/Olhos-de-aguia-Ground-Control-Station-GCS-.git
cd Olhos-de-aguia-Ground-Control-Station-GCS-
python -m venv .venv
# Windows: .venv\Scripts\activate   |   Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python app/main.py
```

Para conectar ao drone, selecione a porta serial e o baud rate (ex.: 115200) na aba **Telemetria**.

## Estrutura

```
app/            inicialização e janela principal
ui/             mapa, painel de missão e painel de conexão
mission/        modelo, validação e armazenamento (JSON) da missão
communication/  cliente MAVLink e telemetria
config/         configurações
tests/          testes automatizados
legacy/         código legado, mantido apenas como referência
```

A arquitetura separa responsabilidades: o modelo não conhece a interface nem envia mensagens MAVLink, o que permite testá-lo sem abrir a janela e sem o drone.

## Segurança

- Desenvolver e testar primeiro sem voo real (simulador e testes de bancada).
- Em bancada com o drone físico, **remover as hélices**.
- Não executar os scripts de `legacy/` (contêm comandos de armar e desarmar) sem revisão técnica e autorização.
- Não realizar voo autônomo sem área segura, supervisão experiente e verificação prévia da missão.
- Antes de voos reais, confirmar o referencial de altitude (frame MAVLink) e definir os limites operacionais.

## Equipe

- Laura Santos Veloso
- Matheus Roberto da Silva Reis

**Orientadores:** Prof. Emmanuel Barreto de Carvalho e Prof. Wilmer Yecid Cordoba Camacho
