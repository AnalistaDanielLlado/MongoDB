
import json
import time
from datetime import datetime
from pathlib import Path

from filelock import FileLock, Timeout
from pymongo.errors import PyMongoError

from processors.DBConnection import DBConnection


# Directorios del proyecto
BASE_DIR = Path(__file__).resolve().parent.parent
LOGS_DIR = BASE_DIR / "logs" / "smart_parking"
REJECTED_DIR = LOGS_DIR / "not_valid"

# Configuración
PROCESSING_DELAY_SECONDS = 10
LOCK_TIMEOUT_SECONDS = 10


def _validate_log(log):
    """
    Comprueba que el registro tenga una estructura válida.
    """

    if not isinstance(log, dict):
        print("Log rechazado: el contenido no es un objeto JSON")
        return False

    required_fields = [
        "log_id",
        "producer_id",
        "device_type",
        "value_type",
        "parking_id",
        "status",
        "timestamp",
        "event_type"
    ]

    if not all(field in log for field in required_fields):
        print("Log rechazado: faltan campos obligatorios")
        return False

    if not isinstance(log["log_id"], str) or not log["log_id"]:
        print("Log rechazado: log_id no válido")
        return False

    if not isinstance(log["producer_id"], str) or not log["producer_id"]:
        print("Log rechazado: producer_id no válido")
        return False

    if log["device_type"] != "PARKING_SENSOR":
        print("Log rechazado: device_type desconocido")
        return False

    if log["value_type"] != "OCCUPANCY":
        print("Log rechazado: value_type desconocido")
        return False

    if not isinstance(log["parking_id"], str) or not log["parking_id"]:
        print("Log rechazado: parking_id no válido")
        return False

    if not isinstance(log["timestamp"], str):
        print("Log rechazado: timestamp no válido")
        return False

    try:
        datetime.fromisoformat(log["timestamp"])
    except ValueError:
        print("Log rechazado: formato de timestamp incorrecto")
        return False

    event_type = log["event_type"]
    status = log["status"]

    # Eventos normales
    if event_type == "NORMAL":
        if status not in ["OCCUPIED", "AVAILABLE"]:
            print("Log rechazado: estado normal no válido")
            return False

    # Eventos anómalos
    elif event_type == "OUTLIER":
        if status != "UNKNOWN":
            print("Log rechazado: anomalía no válida")
            return False

    else:
        print("Log rechazado: event_type desconocido")
        return False

    return True


def _normalize_log(log):
    """
    Normaliza el registro para almacenarlo en MongoDB.
    """

    normalized_log = {
        "device_type": "PARKING_SENSOR",
        "timestamp": log["timestamp"],
        "measurements": {
            "parking_id": log["parking_id"],
            "status": log["status"],
            "event_type": log["event_type"]
        }
    }

    return normalized_log


def _write_log(log_to_write):
    """
    Inserta el registro normalizado en MongoDB.
    """

    connection = None

    try:
        connection = DBConnection.get_connection()

        collection = connection["smart_parking"]["parking_events"]

        insert_result = collection.insert_one(log_to_write)

        if insert_result.acknowledged:
            print("Log insertado correctamente en MongoDB")
            print("MongoDB ID:", insert_result.inserted_id)
            return True

        return False

    except PyMongoError as error:
        print("Error de MongoDB:", error)
        return False

    finally:
        if connection is not None:
            connection.close()


def _move_rejected_log(log_path):
    """
    Mueve los registros inválidos a not_valid.
    """

    REJECTED_DIR.mkdir(parents=True, exist_ok=True)

    destination = REJECTED_DIR / log_path.name

    log_path.replace(destination)

    print("Log rechazado guardado:", destination.name)


def _process_log(log_path):
    """
    Procesa un archivo JSON individual.
    """

    print("\nProcesando:", log_path.name)

    lock = FileLock(
        str(log_path) + ".lock",
        timeout=LOCK_TIMEOUT_SECONDS
    )

    try:
        with lock:

            if not log_path.exists():
                return "NOT_FOUND"

            try:
                with open(log_path, "r", encoding="utf-8") as json_file:
                    log = json.load(json_file)

            except (json.JSONDecodeError, UnicodeDecodeError):
                print("JSON corrupto:", log_path.name)
                _move_rejected_log(log_path)
                return "REJECTED"

            if not _validate_log(log):
                _move_rejected_log(log_path)
                return "REJECTED"

            normalized_log = _normalize_log(log)

            print("Log normalizado:", normalized_log)

            if _write_log(normalized_log):
                log_path.unlink()
                print("Archivo procesado y eliminado:", log_path.name)
                return "PROCESSED"

            return "ERROR"

    except Timeout:
        print("Timeout: archivo bloqueado:", log_path.name)
        return "LOCKED"

    except OSError as error:
        print("Error de acceso al archivo:", error)
        return "ERROR"


def main():
    """
    Ejecuta el procesador continuamente.
    """

    print("Iniciando Smart Parking Log Processor")
    print("Directorio de logs:", LOGS_DIR)

    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    REJECTED_DIR.mkdir(parents=True, exist_ok=True)

    while True:

        logs_processed = 0
        logs_rejected = 0
        logs_with_errors = 0

        pending_logs = sorted(LOGS_DIR.glob("*.json"))

        if not pending_logs:
            print("No hay logs pendientes")

        else:
            for pending_log in pending_logs:

                result = _process_log(pending_log)

                if result == "PROCESSED":
                    logs_processed += 1

                elif result == "REJECTED":
                    logs_rejected += 1

                elif result == "ERROR":
                    logs_with_errors += 1

        print("\n========== RESUMEN ==========")
        print("Logs guardados en MongoDB:", logs_processed)
        print("Logs rechazados:", logs_rejected)
        print("Logs con errores:", logs_with_errors)
        print("=============================\n")

        time.sleep(PROCESSING_DELAY_SECONDS)


if __name__ == "__main__":
    main()
