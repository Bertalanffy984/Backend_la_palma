from decimal import Decimal

from psycopg.errors import CheckViolation, NoDataFound, NumericValueOutOfRange

from app.database.postgres import Conexion, Fila
from app.models.errores import ErrorOperacion
from app.models.pagos import ResultadoConfirmacion
from app.repositories import pagos as repositorio
from app.repositories.jornadas import bloquear_jornada
from app.services.jornadas import obtener_jornada


def listar_pagos(conexion: Conexion, jornada_id: int, limite: int, offset: int) -> list[Fila]:
    obtener_jornada(conexion, jornada_id)
    return repositorio.listar_pagos(conexion, jornada_id, limite, offset)


def liquidar_jornada(conexion: Conexion, jornada_id: int) -> None:
    if bloquear_jornada(conexion, jornada_id) is None:
        raise ErrorOperacion("recurso_no_encontrado")
    try:
        repositorio.liquidar_jornada(conexion, jornada_id)
    except NoDataFound as exc:
        raise ErrorOperacion("recurso_no_encontrado") from exc
    except (CheckViolation, NumericValueOutOfRange) as exc:
        raise ErrorOperacion("operacion_invalida") from exc


def confirmar_pago(
    conexion: Conexion,
    pago_id: int,
    encargado_id: int,
    kg_vistos: Decimal,
    importe_visto: Decimal,
) -> ResultadoConfirmacion:
    try:
        return repositorio.confirmar_pago(conexion, pago_id, encargado_id, kg_vistos, importe_visto)
    except (CheckViolation, NumericValueOutOfRange) as exc:
        raise ErrorOperacion("operacion_invalida") from exc
