from datetime import date
from decimal import Decimal
from typing import Any

from psycopg import Connection

from app.models.precios import Precio


def listar_precios(
    conexion: Connection[dict[str, Any]],
    compradora_id: int | None,
    desde: date | None,
    hasta: date | None,
    limite: int,
    offset: int,
) -> list[Precio]:
    filas = conexion.execute(
        """
        SELECT id, fk_compradora, fecha, precio_carga_seco, precio_carga_mojado
        FROM cafetero.precios
        WHERE (%(compradora)s::integer IS NULL OR fk_compradora = %(compradora)s)
          AND (%(desde)s::date IS NULL OR fecha >= %(desde)s)
          AND (%(hasta)s::date IS NULL OR fecha <= %(hasta)s)
        ORDER BY fecha DESC, id DESC
        LIMIT %(limite)s OFFSET %(offset)s
        """,
        {
            "compradora": compradora_id,
            "desde": desde,
            "hasta": hasta,
            "limite": limite,
            "offset": offset,
        },
    ).fetchall()
    return [Precio(**fila) for fila in filas]


def obtener_precio(conexion: Connection[dict[str, Any]], precio_id: int) -> Precio | None:
    fila = conexion.execute(
        """
        SELECT id, fk_compradora, fecha, precio_carga_seco, precio_carga_mojado
        FROM cafetero.precios WHERE id = %s
        """,
        (precio_id,),
    ).fetchone()
    return Precio(**fila) if fila is not None else None


def registrar_precio(
    conexion: Connection[dict[str, Any]],
    compradora_id: int,
    fecha: date,
    precio_seco: Decimal,
    precio_mojado: Decimal,
) -> Precio:
    fila = conexion.execute(
        """
        INSERT INTO cafetero.precios (fk_compradora, fecha, precio_carga_seco, precio_carga_mojado)
        VALUES (%s, %s, %s, %s)
        RETURNING id, fk_compradora, fecha, precio_carga_seco, precio_carga_mojado
        """,
        (compradora_id, fecha, precio_seco, precio_mojado),
    ).fetchone()
    if fila is None:
        raise RuntimeError("El nuevo precio no devolvió un registro")
    return Precio(**fila)


def eliminar_precio(conexion: Connection[dict[str, Any]], precio_id: int) -> bool:
    return (
        conexion.execute(
            "DELETE FROM cafetero.precios WHERE id = %s RETURNING id", (precio_id,)
        ).fetchone()
        is not None
    )
