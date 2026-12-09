"""
Arquivo: mission_storage.py
Descrição: Gerencia o armazenamento das missões.
Responsabilidade: Salvar e carregar missões utilizando arquivos JSON.
Projeto: Olhos de Águia
"""

from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any

SCHEMA_VERSION = 1
VALID_MISSION_TYPES = {"model", "waypoints"}

def build_mission_payload(
    mission_type: str,
    commands: list[dict[str, Any]] | None = None,
    waypoints: list[dict[str, Any]] | None = None,
    name: str | None = None,
) -> dict[str, Any]:
    """Cria a estrutura padrão de missão para serialização em JSON."""

    if mission_type not in VALID_MISSION_TYPES:
        raise ValueError(f"Tipo de missão inválido: {mission_type!r}")

    return {
        "schema_version": SCHEMA_VERSION,
        "mission_type": mission_type,
        "name": name or f"Missão ({mission_type})",
        "saved_at": datetime.now(timezone.utc).isoformat(),
        "commands": commands if commands is not None else [],
        "waypoints": waypoints if waypoints is not None else [],
    }


def save_mission_to_json(file_path: str | Path, mission_data: dict[str, Any]) -> Path:
    """Salva os dados da missão em um arquivo JSON formatado."""

    if not isinstance(mission_data, dict):
        raise ValueError("Os dados da missão devem ser um dicionário.")

    mission_type = mission_data.get("mission_type")

    if mission_type not in VALID_MISSION_TYPES:
        raise ValueError(f"Tipo de missão inválido ao salvar: {mission_type!r}")

    data = {
        **mission_data,
        "schema_version": SCHEMA_VERSION,
        "saved_at": datetime.now(timezone.utc).isoformat(),
    }

    commands = data.get("commands", [])
    waypoints = data.get("waypoints", [])

    if not isinstance(commands, list) or not isinstance(waypoints, list):
        raise ValueError("Os campos 'commands' e 'waypoints' devem ser listas.")

    path = Path(file_path)

    if path.suffix.lower() != ".json":
        path = path.with_suffix(".json")

    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    return path


def load_mission_from_json(file_path: str | Path) -> dict[str, Any]:
    path = Path(file_path)

    if not path.is_file():
        raise FileNotFoundError(f"Arquivo de missão não encontrado: {path}")

    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)

    if not isinstance(data, dict):
        raise ValueError("O arquivo JSON da missão deve conter um objeto raiz.")

    mission_type = data.get("mission_type")

    if mission_type not in VALID_MISSION_TYPES:
        raise ValueError(f"Tipo de missão inválido no arquivo: {mission_type!r}")

    schema_version = data.get("schema_version", SCHEMA_VERSION)

    if schema_version != SCHEMA_VERSION:
        raise ValueError(
            f"Versão de esquema não suportada: {schema_version}"
        )

    commands = data.get("commands", [])
    waypoints = data.get("waypoints", [])

    if not isinstance(commands, list) or not isinstance(waypoints, list):
        raise ValueError("Os campos 'commands' e 'waypoints' devem ser listas.")

    if mission_type == "model":
        for command in commands:
            if not isinstance(command, dict):
                raise ValueError("Cada comando deve ser um objeto.")

            if not isinstance(command.get("command"), str):
                raise ValueError("Comando sem identificador válido.")

    if mission_type == "waypoints":
        for waypoint in waypoints:
            if not isinstance(waypoint, dict):
                raise ValueError("Cada waypoint deve ser um objeto.")
            if "lat" not in waypoint or "lng" not in waypoint:
                raise ValueError("Cada waypoint deve conter 'lat' e 'lng'.")

    data.setdefault("schema_version", SCHEMA_VERSION)
    data.setdefault("commands", [])
    data.setdefault("waypoints", [])
    data.setdefault("name", f"Missão ({mission_type})")

    return data