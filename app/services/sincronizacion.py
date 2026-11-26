import logging
from datetime import UTC, datetime
from decimal import DecimalException
from enum import Enum, auto
from typing import Any

from bson.decimal128 import Decimal128
from bson.errors import BSONError
from bson.int64 import Int64
from pymongo.collection import Collection
from pymongo.errors import PyMongoError

from app.database.mongo import CAMPOS_DECIMALES
from app.database.postgres import PostgresPool
from app.models.sincronizacion import TareaSincronizacion
from app.repositories.sincronizacion import (
    confirmar_tarea,
    guardar_resumen,
    programar_reintento,
    reclamar_tarea,
)

logger = logging.getLogger(__name__)


class ResultadoSincronizacion(Enum):
    SIN_PENDIENTES = auto()
    GUARDADO = auto()
    REINTENTAR = auto()
    SUPERADA = auto()


class RevisionMongoIncompatible(ValueError):
    pass


def convertir_decimales(datos: dict[str, Any]) -> dict[str, Any]:
    return {**datos, **{campo: Decimal128(datos[campo]) for campo in CAMPOS_DECIMALES}}


def documento_bson(tarea: TareaSincronizacion) -> dict[str, Any]:
    metadatos = {
        "_id": tarea.id_jornada,
        "revision": Int64(tarea.revision),
        "sincronizado_en": datetime.now(UTC),
    }
    resumen = tarea.resumen
    if resumen is None:
        return {**metadatos, "eliminado": True}

    fecha = datetime.fromisoformat(resumen["fecha_inicio"])
    if fecha.utcoffset() is None:
        raise ValueError("fecha_inicio debe tener zona horaria")
    return {
        **resumen,
        **metadatos,
        "fecha_inicio": fecha.astimezone(UTC),
        "precio_pagar_kg": Decimal128(resumen["precio_pagar_kg"]),
        "participantes": [convertir_decimales(fila) for fila in resumen["participantes"]],
        "totales": convertir_decimales(resumen["totales"]),
    }


def procesar_tarea(
    postgres: PostgresPool,
    coleccion: Collection[dict[str, Any]],
    segundos_reserva: int,
    id_jornada: int | None = None,
) -> ResultadoSincronizacion:
    with postgres.connection() as connection:
        tarea = reclamar_tarea(connection, segundos_reserva, id_jornada)
    if tarea is None:
        return ResultadoSincronizacion.SIN_PENDIENTES

    try:
        if not guardar_resumen(coleccion, documento_bson(tarea)):
            raise RevisionMongoIncompatible
    except (PyMongoError, BSONError, DecimalException, KeyError, TypeError, ValueError) as exc:
        espera = min(300, 2 ** min(tarea.intentos, 9))
        motivo = type(exc).__name__
        with postgres.connection() as connection:
            reintento = programar_reintento(connection, tarea, espera, motivo)
        if not reintento:
            return ResultadoSincronizacion.SUPERADA
        logger.warning(
            "Reintento para la jornada %s en %s s (%s)", tarea.id_jornada, espera, motivo
        )
        return ResultadoSincronizacion.REINTENTAR

    with postgres.connection() as connection:
        confirmada = confirmar_tarea(connection, tarea)
    if not confirmada:
        return ResultadoSincronizacion.SUPERADA
    logger.info("Jornada %s procesada hasta la revisión %s", tarea.id_jornada, tarea.revision)
    return ResultadoSincronizacion.GUARDADO
