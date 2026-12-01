from datetime import datetime
from decimal import Decimal

from psycopg.errors import (
    CheckViolation,
    ForeignKeyViolation,
    NumericValueOutOfRange,
    RaiseException,
    UniqueViolation,
)

from app.database.postgres import Conexion, Fila
from app.models.errores import ErrorOperacion
from app.models.pesajes import Pesaje
from app.repositories import recoleccion as repositorio
from app.repositories.jornadas import bloquear_jornada, bloquear_jornada_por_participacion
from app.services.jornadas import obtener_jornada
from app.utils.fechas import hora_local


def _validar_jornada_abierta(jornada: Fila | None) -> None:
    if jornada is None:
        raise ErrorOperacion("recurso_no_encontrado")
    if jornada["fecha_fin"] is not None:
        raise ErrorOperacion("recoleccion_jornada_cerrada")


def requerir_jornada_abierta_para_participacion(conexion: Conexion, participacion_id: int) -> None:
    _validar_jornada_abierta(bloquear_jornada_por_participacion(conexion, participacion_id))


def inscribir_participante(
    conexion: Conexion,
    jornada_id: int,
    trabajador_id: int,
    fecha_contratacion: datetime | None,
) -> Fila:
    _validar_jornada_abierta(bloquear_jornada(conexion, jornada_id))
    if repositorio.buscar_participacion(conexion, jornada_id, trabajador_id):
        raise ErrorOperacion("participacion_duplicada")
    fecha = hora_local(fecha_contratacion) if fecha_contratacion is not None else None
    try:
        return repositorio.inscribir_participante(conexion, jornada_id, trabajador_id, fecha)
    except ForeignKeyViolation as exc:
        raise ErrorOperacion("recurso_no_encontrado") from exc


def listar_pesajes(conexion: Conexion, jornada_id: int, limite: int, offset: int) -> list[Pesaje]:
    obtener_jornada(conexion, jornada_id)
    return repositorio.listar_pesajes(conexion, jornada_id, limite, offset)


def registrar_pesaje(
    conexion: Conexion, participacion_id: int, fecha: datetime, kg: Decimal, encargado_id: int
) -> Pesaje:
    requerir_jornada_abierta_para_participacion(conexion, participacion_id)
    try:
        return repositorio.registrar_pesaje(
            conexion, participacion_id, hora_local(fecha), kg, encargado_id
        )
    except UniqueViolation as exc:
        raise ErrorOperacion("pesaje_duplicado") from exc
    except RaiseException as exc:
        raise ErrorOperacion("recurso_no_encontrado") from exc


def corregir_pesaje(
    conexion: Conexion, participacion_id: int, fecha: datetime, kg: Decimal, encargado_id: int
) -> Pesaje:
    requerir_jornada_abierta_para_participacion(conexion, participacion_id)
    try:
        return repositorio.corregir_pesaje(
            conexion, participacion_id, hora_local(fecha), kg, encargado_id
        )
    except RaiseException as exc:
        raise ErrorOperacion("pesaje_no_modificable") from exc


def inactivar_pesaje(
    conexion: Conexion, participacion_id: int, fecha: datetime, encargado_id: int
) -> None:
    requerir_jornada_abierta_para_participacion(conexion, participacion_id)
    try:
        repositorio.inactivar_pesaje(conexion, participacion_id, hora_local(fecha), encargado_id)
    except RaiseException as exc:
        raise ErrorOperacion("pesaje_no_modificable") from exc
    except (CheckViolation, NumericValueOutOfRange) as exc:
        raise ErrorOperacion("operacion_invalida") from exc


def reactivar_pesaje(
    conexion: Conexion, participacion_id: int, fecha: datetime, encargado_id: int
) -> Pesaje:
    requerir_jornada_abierta_para_participacion(conexion, participacion_id)
    try:
        return repositorio.reactivar_pesaje(
            conexion, participacion_id, hora_local(fecha), encargado_id
        )
    except RaiseException as exc:
        raise ErrorOperacion("pesaje_no_modificable") from exc
    except (CheckViolation, NumericValueOutOfRange) as exc:
        raise ErrorOperacion("operacion_invalida") from exc
