from typing import Any

from app.database.postgres import Conexion
from app.models.ventas import TipoCafe


def ventas_por_jornada_y_compradora(
    conexion: Conexion,
    *,
    fk_jornada: int | None,
    fk_compradora: int | None,
    tipo_cafe: TipoCafe | None,
    limite: int,
    offset: int,
) -> list[dict[str, Any]]:
    return conexion.execute(
        """
        SELECT v.fk_jornada, v.fk_compradora,
               COALESCE(c.nombre_compradora, MIN(v.nombre_compradora)) AS nombre_compradora,
               v.tipo_cafe, COUNT(*) AS numero_ventas,
               SUM(v.peso_cafe) AS kg_vendidos, SUM(v.valor_total) AS ingresos
        FROM cafetero.v_detalle_venta AS v
        LEFT JOIN cafetero.compradora_cafe AS c ON c.id = v.fk_compradora
        WHERE (%(fk_jornada)s::integer IS NULL OR v.fk_jornada = %(fk_jornada)s)
          AND (%(fk_compradora)s::integer IS NULL OR v.fk_compradora = %(fk_compradora)s)
          AND (%(tipo_cafe)s::text IS NULL OR v.tipo_cafe = %(tipo_cafe)s)
        GROUP BY v.fk_jornada, v.fk_compradora, c.nombre_compradora, v.tipo_cafe
        ORDER BY v.fk_jornada DESC, v.fk_compradora, v.tipo_cafe
        LIMIT %(limite)s OFFSET %(offset)s
        """,
        {
            "fk_jornada": fk_jornada,
            "fk_compradora": fk_compradora,
            "tipo_cafe": tipo_cafe.value if tipo_cafe else None,
            "limite": limite,
            "offset": offset,
        },
    ).fetchall()
