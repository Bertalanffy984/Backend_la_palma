from datetime import date
from decimal import Decimal
from typing import Any

from app.database.postgres import Conexion
from app.models.ventas import FiltrosVenta, TipoCafe
from app.repositories.usuarios import PERFILES_ENCARGADOS

DETALLE_VENTA = f"""
    SELECT v.id, v.fk_jornada, v.fk_encargado, e.nombre_encargado,
           v.fk_precio, v.fk_compradora,
           COALESCE(c.nombre_compradora, v.nombre_compradora) AS nombre_compradora,
           v.tipo_cafe, v.fecha_venta, v.peso_cafe, v.precio_carga,
           v.precio_kg_venta, v.cantidad_cargas, v.valor_total
    FROM cafetero.v_detalle_venta AS v
    LEFT JOIN cafetero.compradora_cafe AS c ON c.id = v.fk_compradora
    LEFT JOIN ({PERFILES_ENCARGADOS}) AS e ON e.id = v.fk_encargado
"""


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
    return conexion.execute(f"{DETALLE_VENTA} WHERE v.id = %s", (venta_id,)).fetchone()


def listar_ventas(
    conexion: Conexion, filtros: FiltrosVenta, limite: int, offset: int
) -> list[dict[str, Any]]:
    return conexion.execute(
        f"""
        {DETALLE_VENTA}
        WHERE (%(fk_jornada)s::integer IS NULL OR v.fk_jornada = %(fk_jornada)s)
          AND (%(fk_compradora)s::integer IS NULL OR v.fk_compradora = %(fk_compradora)s)
          AND (%(tipo_cafe)s::text IS NULL OR v.tipo_cafe = %(tipo_cafe)s)
          AND (%(desde)s::date IS NULL OR v.fecha_venta >= %(desde)s)
          AND (%(hasta)s::date IS NULL OR v.fecha_venta <= %(hasta)s)
        ORDER BY v.fecha_venta DESC, v.id DESC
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
