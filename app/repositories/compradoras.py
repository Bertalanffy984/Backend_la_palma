from typing import Any

from psycopg import Connection

from app.models.compradoras import Compradora


def listar_compradoras(
    conexion: Connection[dict[str, Any]], limite: int, offset: int
) -> list[Compradora]:
    filas = conexion.execute(
        """
        SELECT id, nombre_compradora, telefono
        FROM cafetero.compradora_cafe
        ORDER BY nombre_compradora, id
        LIMIT %s OFFSET %s
        """,
        (limite, offset),
    ).fetchall()
    return [Compradora(**fila) for fila in filas]


def obtener_compradora(
    conexion: Connection[dict[str, Any]], compradora_id: int
) -> Compradora | None:
    fila = conexion.execute(
        "SELECT id, nombre_compradora, telefono FROM cafetero.compradora_cafe WHERE id = %s",
        (compradora_id,),
    ).fetchone()
    return Compradora(**fila) if fila is not None else None


def crear_compradora(
    conexion: Connection[dict[str, Any]], nombre: str, telefono: str | None
) -> Compradora:
    fila = conexion.execute(
        """
        INSERT INTO cafetero.compradora_cafe (nombre_compradora, telefono)
        VALUES (%s, %s)
        RETURNING id, nombre_compradora, telefono
        """,
        (nombre, telefono),
    ).fetchone()
    if fila is None:
        raise RuntimeError("La nueva compradora no devolvió un registro")
    return Compradora(**fila)


def actualizar_compradora(
    conexion: Connection[dict[str, Any]], compradora_id: int, nombre: str, telefono: str | None
) -> Compradora | None:
    fila = conexion.execute(
        """
        UPDATE cafetero.compradora_cafe
        SET nombre_compradora = %s, telefono = %s
        WHERE id = %s
        RETURNING id, nombre_compradora, telefono
        """,
        (nombre, telefono, compradora_id),
    ).fetchone()
    return Compradora(**fila) if fila is not None else None


def eliminar_compradora(conexion: Connection[dict[str, Any]], compradora_id: int) -> bool:
    return (
        conexion.execute(
            "DELETE FROM cafetero.compradora_cafe WHERE id = %s RETURNING id", (compradora_id,)
        ).fetchone()
        is not None
    )
