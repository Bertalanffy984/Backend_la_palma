from datetime import date
from decimal import Decimal
from typing import Any

from app.database.postgres import Conexion
from app.models.ventas import FiltrosVenta, TipoCafe


def insertar_venta(
    conexion: Conexion,
    *,
    fk_jornada: int,
    fk_encargado: int,
    fk_precio: int,
    tipo_cafe: TipoCafe,
    fecha_venta: date,
    peso_cafe: Decimal,
) -> int:
    fila = conexion.execute(
        """
        INSERT INTO cafetero.venta (fk_jornada, fk_encargado, fk_precio, tipo_cafe, fecha_venta, peso_cafe)
        VALUES (%s, %s, %s, %s, %s, %s)
        RETURNING id
        """,
        (fk_jornada, fk_encargado, fk_precio, tipo_cafe.value, fecha_venta, peso_cafe),
    ).fetchone()
    if fila is None:
        raise RuntimeError("La venta registrada no devolvió su identificador")
    return fila["id"]


def obtener_venta(conexion: Conexion, venta_id: int) -> dict[str, Any] | None:
    return conexion.execute(
        "SELECT * FROM cafetero.v_detalle_venta WHERE id = %s", (venta_id,)
    ).fetchone()


def listar_ventas(
    conexion: Conexion, filtros: FiltrosVenta, limite: int, offset: int
) -> list[dict[str, Any]]:
    return conexion.execute(
        """
        SELECT * FROM cafetero.v_detalle_venta
        WHERE (%(fk_jornada)s::integer IS NULL OR fk_jornada = %(fk_jornada)s)
          AND (%(fk_compradora)s::integer IS NULL OR fk_compradora = %(fk_compradora)s)
          AND (%(tipo_cafe)s::text IS NULL OR tipo_cafe = %(tipo_cafe)s)
          AND (%(desde)s::date IS NULL OR fecha_venta >= %(desde)s)
          AND (%(hasta)s::date IS NULL OR fecha_venta <= %(hasta)s)
        ORDER BY fecha_venta DESC, id DESC
        LIMIT %(limite)s OFFSET %(offset)s
        """,
        {
            "fk_jornada": filtros.fk_jornada,
            "fk_compradora": filtros.fk_compradora,
            "tipo_cafe": filtros.tipo_cafe.value if filtros.tipo_cafe else None,
            "desde": filtros.desde,
            "hasta": filtros.hasta,
            "limite": limite,
            "offset": offset,
        },
    ).fetchall()
