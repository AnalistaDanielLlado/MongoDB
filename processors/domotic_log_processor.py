
import json
import math
import time
from numbers import Real
from pathlib import Path

from filelock import FileLock, Timeout
from pymongo.errors import PyMongoError

from DBConnection import DBConnection


# ============================================================
# CONFIGURACIÓN
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent
LOGS_DIR = BASE_DIR / "logs"
REJECTED_DIR = LOGS_DIR / "not_valid"

PROCESSING_DELAY_SECONDS = 10
LOCK_TIMEOUT_SECONDS = 10


# ============================================================
# VALIDACIÓN DE TIPOS DE DATOS
# ============================================================

def _is_valid_number(value):
    """
    Comprueba que el valor sea numérico y finito.
    Evita aceptar booleanos como números.
    """

    return (
        isinstance(value, Real)
        and not isinstance(value, bool)
        and math.isfinite(value)
    )


# ============================================================
# VALIDACIÓN DE LOGS
# ============================================================

def _validate_thermostat_log(log):
    print("TRACE validate_thermostat_log")

    temperature = log.get("temperature")
    humidity = log.get("humidity")

    if not _is_valid_number(temperature):
        print("TRACE temperature no numérica")
        return False

    if not _is_valid_number(humidity):
        print("TRACE humidity no numérica")
        return False

    if not 10 <= temperature <= 40:
        print("TRACE temperature no válida")
        return False

    if not 10 <= humidity <= 95:
        print("TRACE humidity no válida")
        return False

    return True


def _validate_air_quality_log(log):
    print("TRACE validate_air_quality_log")

    co2_level = log.get("co2_level")
    particle_level = log.get("particle_level")

    if not _is_valid_number(co2_level):
        print("TRACE co2_level no numérico")
        return False

    if not _is_valid_number(particle_level):
        print("TRACE particle_level no numérico")
        return False

    if not 400 <= co2_level <= 5000:
        print("TRACE calidad del aire: CO2 no válido")
        return False

    if not 0 <= particle_level <= 150:
        print("TRACE calidad del aire: partículas no válidas")
        return False

    return True


def _validate_log(log):
    print("TRACE validate_log")

    if not isinstance(log, dict):
        print("TRACE el contenido del log no es un objeto JSON")
        return False

    required_fields = [
        "log_id",
        "producer_id",
        "device_type",
        "value_type"
    ]

    if not all(field in log for field in required_fields):
        print("TRACE faltan campos obligatorios")
        return False

    if not isinstance(log["log_id"], str) or not log["log_id"]:
        print("TRACE log_id no válido")
        return False

    if not isinstance(log["producer_id"], str) or not log["producer_id"]:
        print("TRACE producer_id no válido")
        return False

    device_type = log["device_type"]

    if device_type in [
        "THERMOSTAT",
        "THERMOSTAT_OLD1",
        "THERMOSTAT_OLD2"
    ]:
        return _validate_thermostat_log(log)

    elif device_type == "AIR_QUALITY":
        return _validate_air_quality_log(log)

    else:
        print("TRACE device_type desconocido")
        return False


# ============================================================
# NORMALIZACIÓN DE LOGS
# ============================================================

def _normalize_log(log):
    """
    Normaliza los logs según el tipo de dispositivo.
    """

    print("TRACE normalize_log")

    if log["device_type"] in [
        "THERMOSTAT",
        "THERMOSTAT_OLD1",
        "THERMOSTAT_OLD2"
    ]:

        normalized_log = {
            "device_type": "THERMOSTAT",
            "measurements": {
                "temperature": log["temperature"],
                "humidity": log["humidity"]
            }
        }

    else:

        normalized_log = {
            "device_type": "AIR_QUALITY",
            "measurements": {
                "co2_level": log["co2_level"],
                "particle_level": log["particle_level"]
            }
        }

    return normalized_log


# ============================================================
# ESCRITURA EN MONGODB
# ============================================================

def _write_log(log_to_write):
    """
    Inserta un log normalizado en MongoDB.
    """

    print("TRACE write_log")

    connection = None

    try:
        connection = DBConnection.get_connection()

        collection = connection["test"]["domotic_log"]

        insert_result = collection.insert_one(log_to_write)

        if insert_result.acknowledged:
            print("TRACE log insertado correctamente en MongoDB")
            print("TRACE MongoDB ID:", insert_result.inserted_id)

            return True

        return False

    except PyMongoError as error:
        print("TRACE error de MongoDB:", error)
        return False

    finally:
        if connection is not None:
            connection.close()


# ============================================================
# GESTIÓN DE LOGS RECHAZADOS
# ============================================================

def _move_rejected_log(log_path):
    """
    Mueve un archivo rechazado a logs/not_valid.
    Se ejecuta mientras el archivo está bloqueado.
    """

    print("TRACE move_rejected_log")

    REJECTED_DIR.mkdir(parents=True, exist_ok=True)

    destination = REJECTED_DIR / log_path.name

    log_path.replace(destination)

    print("TRACE fichero rechazado guardado:", destination.name)


# ============================================================
# PROCESAMIENTO INDIVIDUAL DE LOGS
# ============================================================

def _process_log(log_path):
    """
    Procesa un archivo JSON:

    1. Adquiere el bloqueo.
    2. Lee el contenido.
    3. Valida el log.
    4. Normaliza el log.
    5. Guarda los válidos en MongoDB.
    6. Mueve los inválidos a not_valid.
    """

    print("TRACE process_log:", log_path.name)

    lock = FileLock(
        str(log_path) + ".lock",
        timeout=LOCK_TIMEOUT_SECONDS
    )

    try:
        with lock:

            # Comprobar que el archivo sigue existiendo
            if not log_path.exists():
                print("TRACE el archivo ya no existe")
                return "NOT_FOUND"

            # Leer JSON
            try:
                with open(log_path, "r", encoding="utf-8") as json_file:
                    log = json.load(json_file)

            except (json.JSONDecodeError, UnicodeDecodeError):
                print("TRACE JSON corrupto:", log_path.name)

                _move_rejected_log(log_path)

                return "REJECTED"

            # Validar log original
            if not _validate_log(log):
                _move_rejected_log(log_path)

                return "REJECTED"

            # Normalizar log
            normalized_log = _normalize_log(log)

            print("TRACE log normalizado:", normalized_log)

            # Guardar log normalizado en MongoDB
            if _write_log(normalized_log):

                # Eliminar archivo después de confirmar la inserción
                log_path.unlink()

                print("TRACE fichero eliminado:", log_path.name)

                return "PROCESSED"

            return "ERROR"

    except Timeout:
        print("TRACE timeout: archivo bloqueado:", log_path.name)
        return "LOCKED"

    except OSError as error:
        print("TRACE error de acceso al archivo:", error)
        return "ERROR"


# ============================================================
# PROCESADOR PRINCIPAL
# ============================================================

def main():
    print("Iniciando domotic processor")
    print("Directorio de logs:", LOGS_DIR)

    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    REJECTED_DIR.mkdir(parents=True, exist_ok=True)

    while True:

        logs_processed = 0
        not_valid_logs_processed = 0
        logs_with_errors = 0

        # Obtener archivos JSON pendientes
        pending_logs = sorted(LOGS_DIR.glob("*.json"))

        if not pending_logs:
            print("No hay logs pendientes")

        else:

            for pending_log in pending_logs:

                result = _process_log(pending_log)

                if result == "PROCESSED":
                    logs_processed += 1

                elif result == "REJECTED":
                    not_valid_logs_processed += 1

                elif result == "ERROR":
                    logs_with_errors += 1

        # Mostrar resumen del procesamiento
        print("\n---------- RESUMEN ----------")
        print(f"Logs guardados en MongoDB: {logs_processed}")
        print(f"Logs rechazados: {not_valid_logs_processed}")
        print(f"Logs con errores: {logs_with_errors}")
        print("-----------------------------\n")

        time.sleep(PROCESSING_DELAY_SECONDS)


if __name__ == "__main__":
    main()
