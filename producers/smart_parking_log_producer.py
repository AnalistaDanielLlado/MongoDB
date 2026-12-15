
import json
import os
import random
import time
import uuid

from datetime import datetime, timezone
from pathlib import Path


# Directorios del proyecto
BASE_DIR = Path(__file__).resolve().parent.parent
LOGS_DIR = BASE_DIR / "logs" / "smart_parking"

# Configuración
GENERATION_DELAY_SECONDS = 3

PARKING_SENSORS = [
    "SENSOR-01",
    "SENSOR-02",
    "SENSOR-03",
    "SENSOR-04"
]

PARKING_IDS = [
    "MAD-001",
    "MAD-002",
    "MAD-003",
    "MAD-004"
]

# Eventos que pueden generar los sensores
EVENT_TYPES = [
    "NORMAL",
    "OUTLIER",
    "INVALID"
]


def _generate_log(sensor_id, parking_id):
    """
    Genera un evento aleatorio de un sensor de parking.
    """

    event_type = random.choices(
        EVENT_TYPES,
        weights=[80, 10, 10],
        k=1
    )[0]

    if event_type == "NORMAL":
        status = random.choice(["OCCUPIED", "AVAILABLE"])

    elif event_type == "OUTLIER":
        status = "UNKNOWN"

    else:
        status = random.choice(["", None, 123])

    log = {
        "log_id": str(uuid.uuid4()),
        "producer_id": sensor_id,
        "device_type": "PARKING_SENSOR",
        "value_type": "OCCUPANCY",
        "parking_id": parking_id,
        "status": status,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "event_type": event_type
    }

    return log


def _write_log(log):
    """
    Guarda un log JSON de forma atómica.
    """

    LOGS_DIR.mkdir(parents=True, exist_ok=True)

    filename = f"{log['log_id']}.json"

    json_path = LOGS_DIR / filename
    tmp_path = LOGS_DIR / f"{filename}.tmp"

    try:
        with open(tmp_path, "w", encoding="utf-8") as json_file:
            json.dump(log, json_file, indent=4, ensure_ascii=False)

        os.replace(tmp_path, json_path)

        print(
            f"Log generado: {filename} | "
            f"Sensor: {log['producer_id']} | "
            f"Estado: {log['status']} | "
            f"Tipo: {log['event_type']}"
        )

    except OSError as error:
        print("Error al guardar el log:", error)


def main():
    """
    Ejecuta el productor continuamente.
    """

    print("Iniciando Smart Parking Log Producer")
    print("Directorio de logs:", LOGS_DIR)

    try:
        while True:

            for sensor_id, parking_id in zip(
                PARKING_SENSORS,
                PARKING_IDS
            ):

                log = _generate_log(sensor_id, parking_id)

                _write_log(log)

            print("-----------------------------------")

            time.sleep(GENERATION_DELAY_SECONDS)

    except KeyboardInterrupt:
        print("\nProductor detenido por el usuario.")


if __name__ == "__main__":
    main()
