
import json
import os
import random
import uuid
import time
from pathlib import Path


# Configuración
BASE_DIR = Path(__file__).resolve().parent.parent
LOGS_DIR = BASE_DIR / "logs"

PRODUCER_ID = str(uuid.uuid4())
GENERATION_DELAY_SECONDS = 3


def _add_thermostat_values(value_type, log):
    print("*TRACE* _add_thermostat_values")

    if value_type == "NORMAL":
        temperature = round(random.uniform(18, 28), 1)
        humidity = round(random.uniform(30, 70), 1)

    elif value_type == "OUTLIER":
        temperature = round(random.choice([
            random.uniform(10, 17),
            random.uniform(29, 40)
        ]), 1)

        humidity = round(random.choice([
            random.uniform(10, 29),
            random.uniform(71, 95)
        ]), 1)

    else:
        temperature = round(random.choice([
            random.uniform(0, 9.9),
            random.uniform(40.1, 60)
        ]), 1)

        humidity = round(random.choice([
            random.uniform(-20, 9.9),
            random.uniform(95.1, 120)
        ]), 1)

    log["temperature"] = temperature
    log["humidity"] = humidity


def _add_air_quality_values(value_type, log):
    print("*TRACE* _add_air_quality_values")

    if value_type == "NORMAL":
        co2_level = round(random.uniform(400, 1000), 1)
        particle_level = random.randint(0, 50)

    elif value_type == "OUTLIER":
        co2_level = round(random.uniform(1001, 5000), 1)
        particle_level = random.randint(51, 150)

    else:
        co2_level = round(random.choice([
            random.uniform(0, 399.9),
            random.uniform(5000.1, 10000)
        ]), 1)

        particle_level = random.choice([
            random.randint(-100, -1),
            random.randint(151, 300)
        ])

    log["co2_level"] = co2_level
    log["particle_level"] = particle_level


def generate_log():
    print("*TRACE* generate_log")

    log_id = str(uuid.uuid4())

    result = {
        "log_id": log_id,
        "producer_id": PRODUCER_ID
    }

    device_type = random.choice([
        "THERMOSTAT",
        "AIR_QUALITY"
    ])

    if device_type == "THERMOSTAT":
        device_type = random.choices(
            [
                "THERMOSTAT",
                "THERMOSTAT_OLD1",
                "THERMOSTAT_OLD2"
            ],
            weights=[0.8, 0.1, 0.1],
            k=1
        )[0]

    result["device_type"] = device_type

    value_type = random.choices(
        [
            "NORMAL",
            "OUTLIER",
            "INVALID"
        ],
        weights=[0.8, 0.1, 0.1],
        k=1
    )[0]

    result["value_type"] = value_type

    if device_type in [
        "THERMOSTAT",
        "THERMOSTAT_OLD1",
        "THERMOSTAT_OLD2"
    ]:
        _add_thermostat_values(value_type, result)

    else:
        _add_air_quality_values(value_type, result)

    print("\n*TRACE* Generando nuevo log")
    print("*TRACE* Producer:", PRODUCER_ID)
    print("*TRACE* Log ID:", log_id)
    print("*TRACE* Device:", device_type)
    print("*TRACE* Value type:", value_type)

    return result


def write_log(log):
    print("*TRACE* write_log")

    LOGS_DIR.mkdir(parents=True, exist_ok=True)

    tmp_path = LOGS_DIR / f"{PRODUCER_ID}_{log['log_id']}.tmp"
    json_path = LOGS_DIR / f"{PRODUCER_ID}_{log['log_id']}.json"

    try:
        with open(tmp_path, "w", encoding="utf-8") as json_file:
            json.dump(
                log,
                json_file,
                ensure_ascii=False,
                indent=4
            )

        # Publicación atómica del archivo JSON
        os.replace(tmp_path, json_path)

        print("*TRACE* Log guardado:", json_path.name)

    finally:
        # Si falla la escritura, limpiamos el temporal
        if tmp_path.exists():
            tmp_path.unlink()


def main():
    print("*TRACE* Iniciando domotic producer")
    print("*TRACE* Producer ID:", PRODUCER_ID)
    print("*TRACE* Directorio:", LOGS_DIR)
    print("*TRACE* Ruta absoluta:", LOGS_DIR.resolve())

    LOGS_DIR.mkdir(parents=True, exist_ok=True)

    while True:
        log = generate_log()
        write_log(log)

        print("*TRACE* Esperando siguiente generación...")
        time.sleep(GENERATION_DELAY_SECONDS)


if __name__ == "__main__":
    main()
