import argparse
import logging
from time import sleep

from psycopg import Error
from psycopg_pool import PoolTimeout
from pydantic import ValidationError
from pymongo.errors import ConfigurationError

from app.config import SyncSettings
from app.database.mongo import coleccion_resumenes, mongo_client
from app.database.postgres import postgres_pool
from app.services.sincronizacion import ResultadoSincronizacion, procesar_tarea

logger = logging.getLogger(__name__)


def main() -> int:
    parser = argparse.ArgumentParser(description="Actualiza los resúmenes pendientes en MongoDB")
    parser.add_argument("--una-vez", action="store_true", help="Procesa hasta una tarea disponible")
    parser.add_argument("--jornada", type=int, help="Procesa solo esta jornada y termina")
    args = parser.parse_args()
    if args.jornada is not None and not 1 <= args.jornada <= 2147483647:
        parser.error("El ID de jornada debe ser un entero positivo de PostgreSQL")

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    try:
        settings = SyncSettings()
    except ValidationError:
        logger.error("La configuración de sincronización en .env está incompleta o no es válida")
        return 2

    una_vez = args.una_vez or args.jornada is not None
    try:
        with (
            postgres_pool(settings, max_size=2) as postgres,
            mongo_client(settings.mongo_uri.get_secret_value()) as mongo,
        ):
            coleccion = coleccion_resumenes(mongo, settings)
            while True:
                try:
                    resultado = procesar_tarea(
                        postgres, coleccion, settings.sync_lease_seconds, args.jornada
                    )
                except (Error, PoolTimeout) as exc:
                    logger.error(
                        "No se pudo procesar la cola de PostgreSQL (%s)", type(exc).__name__
                    )
                    if una_vez:
                        return 1
                    sleep(settings.sync_poll_seconds)
                    continue
                if una_vez:
                    if resultado == ResultadoSincronizacion.SIN_PENDIENTES:
                        logger.info("No hay tareas disponibles")
                    return int(resultado == ResultadoSincronizacion.REINTENTAR)
                if resultado == ResultadoSincronizacion.SIN_PENDIENTES:
                    sleep(settings.sync_poll_seconds)
    except KeyboardInterrupt:
        return 0
    except (ConfigurationError, ValueError):
        logger.error("Revisa MONGO_URI y el nombre de la colección en .env")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
