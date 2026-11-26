from typing import Any

from bson import BSON
from psycopg import Connection
from pymongo import ReadPreference
from pymongo.collection import Collection
from pymongo.errors import DuplicateKeyError
from pymongo.read_concern import ReadConcern

from app.models.sincronizacion import TareaSincronizacion


def reclamar_tarea(
    connection: Connection[dict[str, Any]], segundos: int, id_jornada: int | None = None
) -> TareaSincronizacion | None:
    fila = connection.execute(
        """
        WITH pendiente AS (
            SELECT id_jornada
            FROM cafetero.sincronizacion_jornada
            WHERE revision > revision_sincronizada
              AND proximo_intento <= clock_timestamp()
              AND (%(jornada)s::integer IS NULL OR id_jornada = %(jornada)s)
            ORDER BY proximo_intento, id_jornada
            LIMIT 1 FOR UPDATE SKIP LOCKED
        )
        UPDATE cafetero.sincronizacion_jornada AS tarea
        SET intentos = tarea.intentos + 1,
            proximo_intento = clock_timestamp() + %(segundos)s * interval '1 second'
        FROM pendiente
        WHERE tarea.id_jornada = pendiente.id_jornada
        RETURNING tarea.id_jornada, revision, intentos, proximo_intento
        """,
        {"segundos": segundos, "jornada": id_jornada},
    ).fetchone()
    if fila is None:
        return None
    vista = connection.execute(
        "SELECT documento FROM cafetero.v_exportar_resumen_jornada WHERE id_jornada = %s",
        (fila["id_jornada"],),
    ).fetchone()
    return TareaSincronizacion(
        fila["id_jornada"],
        fila["revision"],
        fila["intentos"],
        fila["proximo_intento"],
        vista["documento"] if vista else None,
    )


def confirmar_tarea(connection: Connection[dict[str, Any]], tarea: TareaSincronizacion) -> bool:
    resultado = connection.execute(
        """
        UPDATE cafetero.sincronizacion_jornada
        SET revision_sincronizada = revision, intentos = 0, ultimo_error = NULL
        WHERE id_jornada = %s AND revision = %s AND proximo_intento = %s
        """,
        (tarea.id_jornada, tarea.revision, tarea.vencimiento),
    )
    return resultado.rowcount == 1


def programar_reintento(
    connection: Connection[dict[str, Any]], tarea: TareaSincronizacion, segundos: int, motivo: str
) -> bool:
    resultado = connection.execute(
        """
        UPDATE cafetero.sincronizacion_jornada
        SET proximo_intento = clock_timestamp() + %s * interval '1 second', ultimo_error = %s
        WHERE id_jornada = %s AND revision = %s AND proximo_intento = %s
        """,
        (segundos, motivo, tarea.id_jornada, tarea.revision, tarea.vencimiento),
    )
    return resultado.rowcount == 1


def guardar_resumen(coleccion: Collection[dict[str, Any]], documento: dict[str, Any]) -> bool:
    filtro = {"_id": documento["_id"]}
    cambios = [
        {
            "$replaceWith": {
                "$cond": [
                    {"$lt": [{"$ifNull": ["$revision", 0]}, documento["revision"]]},
                    {"$literal": documento},
                    "$$ROOT",
                ]
            }
        }
    ]
    try:
        resultado = coleccion.update_one(filtro, cambios, upsert=True)
    except DuplicateKeyError:
        resultado = coleccion.update_one(filtro, cambios)
        if not resultado.matched_count:
            raise

    if resultado.modified_count or resultado.upserted_id is not None:
        return True

    # Un upsert sin cambios puede ser un reintento o una revisión descartada.
    guardado = coleccion.with_options(
        read_concern=ReadConcern("majority"), read_preference=ReadPreference.PRIMARY
    ).find_one(filtro, {"sincronizado_en": 0})
    contenido = {campo: valor for campo, valor in documento.items() if campo != "sincronizado_en"}
    esperado = BSON.encode(contenido, codec_options=coleccion.codec_options).decode(
        coleccion.codec_options
    )
    return guardado == esperado


def consultar_estado(connection: Connection[dict[str, Any]], id_jornada: int) -> dict | None:
    return connection.execute(
        """
        SELECT id_jornada, revision, revision_sincronizada, intentos,
               revision = revision_sincronizada AS sincronizado,
               CASE WHEN revision > revision_sincronizada THEN proximo_intento END AS proximo_intento,
               ultimo_error
        FROM cafetero.sincronizacion_jornada
        WHERE id_jornada = %s
        """,
        (id_jornada,),
    ).fetchone()
