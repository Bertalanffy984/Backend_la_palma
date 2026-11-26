from typing import Any

from psycopg import sql

from app.database.postgres import Conexion
from app.models.trabajadores import Trabajador

_CONSULTA_TRABAJADORES = """
    SELECT t.id, t.documento, t.nombre_1, t.nombre_2, t.apellido_1, t.apellido_2,
           t.telefono, t.fk_vereda, v.nombre AS vereda, v.fk_municipio, m.nombre AS municipio
    FROM cafetero.trabajador t
    JOIN cafetero.vereda v ON v.id = t.fk_vereda
    JOIN cafetero.municipio m ON m.id = v.fk_municipio
"""


def listar(
    conexion: Conexion,
    documento: str | None,
    vereda_id: int | None,
    municipio_id: int | None,
    limite: int,
    offset: int,
) -> list[Trabajador]:
    filas = conexion.execute(
        _CONSULTA_TRABAJADORES
        + """
        WHERE (%(documento)s::text IS NULL OR t.documento = %(documento)s)
          AND (%(vereda)s::integer IS NULL OR v.id = %(vereda)s)
          AND (%(municipio)s::integer IS NULL OR m.id = %(municipio)s)
        ORDER BY t.id
        LIMIT %(limite)s OFFSET %(offset)s
        """,
        {
            "documento": documento,
            "vereda": vereda_id,
            "municipio": municipio_id,
            "limite": limite,
            "offset": offset,
        },
    ).fetchall()
    return [Trabajador(**fila) for fila in filas]


def consultar(conexion: Conexion, trabajador_id: int) -> Trabajador | None:
    fila = conexion.execute(_CONSULTA_TRABAJADORES + "WHERE t.id = %s", (trabajador_id,)).fetchone()
    return Trabajador(**fila) if fila is not None else None


def crear(conexion: Conexion, datos: dict[str, Any]) -> int:
    fila = conexion.execute(
        """
        INSERT INTO cafetero.trabajador
            (documento, nombre_1, nombre_2, apellido_1, apellido_2, telefono, fk_vereda)
        VALUES (%(documento)s, %(nombre_1)s, %(nombre_2)s, %(apellido_1)s, %(apellido_2)s,
                %(telefono)s, %(fk_vereda)s)
        RETURNING id
        """,
        datos,
    ).fetchone()
    if fila is None:
        raise RuntimeError("El nuevo trabajador no devolvió un identificador.")
    return fila["id"]


def actualizar(conexion: Conexion, trabajador_id: int, cambios: dict[str, Any]) -> bool:
    asignaciones = sql.SQL(", ").join(
        sql.SQL("{} = %s").format(sql.Identifier(columna)) for columna in cambios
    )
    return (
        conexion.execute(
            sql.SQL("UPDATE cafetero.trabajador SET {} WHERE id = %s RETURNING id").format(
                asignaciones
            ),
            (*cambios.values(), trabajador_id),
        ).fetchone()
        is not None
    )


def eliminar(conexion: Conexion, trabajador_id: int) -> bool:
    return (
        conexion.execute(
            "DELETE FROM cafetero.trabajador WHERE id = %s RETURNING id", (trabajador_id,)
        ).fetchone()
        is not None
    )
