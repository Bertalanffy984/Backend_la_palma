from decimal import Decimal

from app.database.postgres import Conexion, Fila
from app.models.pagos import ResultadoConfirmacion


def listar_pagos(conexion: Conexion, jornada_id: int, limite: int, offset: int) -> list[Fila]:
    return conexion.execute(
        """
        SELECT id_pago, fk_jornada, fk_trabajador, trabajador, total_kg_recolectados,
               total_pagar, estado_pago, fecha_pago, fk_encargado, encargado
        FROM cafetero.v_pagos_jornada
        WHERE fk_jornada = %s
        ORDER BY id_pago
        LIMIT %s OFFSET %s
        """,
        (jornada_id, limite, offset),
    ).fetchall()


def liquidar_jornada(conexion: Conexion, jornada_id: int) -> None:
    estado = conexion.execute(
        "SELECT cafetero.jornada_por_liquidar(%s::integer) AS pendiente", (jornada_id,)
    ).fetchone()
    if estado and estado["pendiente"]:
        conexion.execute("CALL cafetero.liquidar_jornada(%s::integer)", (jornada_id,))


def confirmar_pago(
    conexion: Conexion,
    pago_id: int,
    encargado_id: int,
    kg_vistos: Decimal,
    importe_visto: Decimal,
) -> ResultadoConfirmacion:
    fila = conexion.execute(
        """
        CALL cafetero.confirmar_pago(%s::integer, %s::integer, %s::numeric, %s::numeric, NULL::text)
        """,
        (pago_id, encargado_id, kg_vistos, importe_visto),
    ).fetchone()
    if fila is None:
        raise RuntimeError("La confirmación de pago no devolvió un resultado")
    return ResultadoConfirmacion(fila["resultado"])
