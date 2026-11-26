from typing import Any

from psycopg import Connection, sql

from app.models.auditoria import FiltrosPesaje, RegistroPesaje


def buscar_pesajes(
    conexion: Connection[dict[str, Any]], filtros: FiltrosPesaje
) -> list[RegistroPesaje]:
    condiciones: list[sql.SQL] = []
    valores = []
    for condicion, valor in (
        (sql.SQL("id_jornada = %s"), filtros.id_jornada),
        (sql.SQL("fk_encargado = %s"), filtros.id_encargado),
        (sql.SQL("fecha_cambio >= %s"), filtros.desde),
        (sql.SQL("fecha_cambio < %s"), filtros.hasta),
    ):
        if valor is not None:
            condiciones.append(condicion)
            valores.append(valor)

    where = sql.SQL("WHERE ") + sql.SQL(" AND ").join(condiciones) if condiciones else sql.SQL("")
    consulta = sql.SQL(
        """
        SELECT id, operacion, fk_participacion, id_jornada, fecha_hora_pesaje,
               kg_anteriores, kg_nuevos, cobrado_anterior, cobrado_nuevo,
               activo_anterior, activo_nuevo, fk_encargado, fecha_cambio
        FROM cafetero.v_auditoria_pesajes
        {}
        ORDER BY fecha_cambio DESC, id DESC
        LIMIT %s OFFSET %s
        """
    ).format(where)
    valores.extend((filtros.por_pagina + 1, (filtros.pagina - 1) * filtros.por_pagina))
    filas = conexion.execute(consulta, valores).fetchall()
    return [RegistroPesaje(**fila) for fila in filas]
