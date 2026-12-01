import argparse
import logging
from asyncio import create_task, to_thread
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from threading import Event

from psycopg import Error
from psycopg_pool import PoolTimeout
from pydantic import ValidationError
from pymongo.errors import ConfigurationError

from app.config import ApiSyncSettings, SyncSettings, WorkerSettings
from app.database.mongo import coleccion_resumenes, mongo_client
from app.database.postgres import PostgresPool, postgres_pool
from app.services.sincronizacion import ResultadoSincronizacion, procesar_tarea

logger = logging.getLogger(__name__)


def consumir_cola(
    postgres: PostgresPool,
    settings: WorkerSettings,
    detener: Event,
    *,
    una_vez: bool = False,
    jornada: int | None = None,
) -> int:
    if settings.mongo_uri is None:
        return 0

    try:
        with mongo_client(settings.mongo_uri.get_secret_value()) as mongo:
            coleccion = coleccion_resumenes(mongo, settings)
            while not detener.is_set():
                try:
                    resultado = procesar_tarea(
                        postgres, coleccion, settings.sync_lease_seconds, jornada
                    )
                except (Error, PoolTimeout) as exc:
                    logger.error(
                        "No se pudo procesar la cola de PostgreSQL (%s)", type(exc).__name__
                    )
                    if una_vez:
                        return 1
                else:
                    if una_vez:
                        if resultado == ResultadoSincronizacion.SIN_PENDIENTES:
                            logger.info("No hay tareas disponibles")
                        return int(resultado == ResultadoSincronizacion.REINTENTAR)
                    if resultado != ResultadoSincronizacion.SIN_PENDIENTES:
                        continue
                detener.wait(settings.sync_poll_seconds)
    except (ConfigurationError, ValueError):
        logger.error("Revisa MONGO_URI y el nombre de la colección en .env")
        return 2
    return 0


@asynccontextmanager
async def sincronizacion_en_api(
    postgres: PostgresPool, settings: ApiSyncSettings | None
) -> AsyncIterator[None]:
    if settings is None or not settings.sync_in_api or settings.mongo_uri is None:
        yield
        return

    detener = Event()
    tarea = create_task(to_thread(consumir_cola, postgres, settings, detener))
    try:
        yield
    finally:
        detener.set()
        await tarea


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
        with postgres_pool(settings, max_size=2) as postgres:
            return consumir_cola(postgres, settings, Event(), una_vez=una_vez, jornada=args.jornada)
    except KeyboardInterrupt:
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
