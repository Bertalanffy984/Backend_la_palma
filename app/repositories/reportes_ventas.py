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
        SELECT fk_jornada, fk_compradora, nombre_compradora, tipo_cafe,
               numero_ventas, kg_vendidos, ingresos
        FROM cafetero.v_ventas_jornada_compradora
        WHERE (%(fk_jornada)s::integer IS NULL OR fk_jornada = %(fk_jornada)s)
          AND (%(fk_compradora)s::integer IS NULL OR fk_compradora = %(fk_compradora)s)
          AND (%(tipo_cafe)s::text IS NULL OR tipo_cafe = %(tipo_cafe)s)
        ORDER BY fk_jornada DESC, fk_compradora, nombre_compradora, tipo_cafe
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
