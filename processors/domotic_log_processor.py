
import json
import time
from pathlib import Path
from DBConnection import DBConnection


BASE_DIR = Path(__file__).resolve().parent.parent
LOGS_DIR = BASE_DIR / "logs"

PROCESSING_DELAY_SECONDS = 10


def _write_log(log_to_write: Path):
    print("*TRACE* write_log")
    print("*TRACE* Intentando procesar:", log_to_write.name)

    connection = None

    try:
        with open(log_to_write, "r", encoding="utf-8") as json_file:
            log = json.load(json_file)

        connection = DBConnection.get_connection()

        collection = connection["test"]["domotic_log"]

        insert_result = collection.insert_one(log)

        if insert_result.acknowledged and insert_result.inserted_id:

            print("*TRACE* Log insertado correctamente en MongoDB")
            print("*TRACE* Log ID:", log["log_id"])

            log_to_write.unlink()

            print("*TRACE* Fichero eliminado:", log_to_write.name)

            return True

        return False

    except Exception as error:
        print("*ERROR* Error procesando el fichero:", log_to_write.name)
        print("*ERROR*", error)

        return False

    finally:
        if connection is not None:
            connection.close()


def main():
    print("*TRACE* Iniciando domotic processor")
    print("*TRACE* Directorio de logs:", LOGS_DIR)

    logs_processed = 0

    while True:

        pending_logs = sorted(LOGS_DIR.glob("*.json"))

        if pending_logs:

            for pending_log in pending_logs:

                if _write_log(pending_log):
                    logs_processed += 1

            print("*TRACE* Se han procesado", logs_processed, "logs correctamente")

            logs_processed = 0

        else:

            print("*TRACE* No hay más logs pendientes de procesamiento")
            print("*TRACE* Esperando antes de volver a comprobar...")

            time.sleep(PROCESSING_DELAY_SECONDS)


if __name__ == "__main__":
    main()
