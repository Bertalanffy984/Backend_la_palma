from datetime import date, datetime
from decimal import Decimal

from app.database.postgres import Conexion, Fila
from app.models.errores import ErrorOperacion
from app.repositories import jornadas as repositorio
from app.utils.fechas import hora_local


def obtener_jornada(conexion: Conexion, jornada_id: int) -> Fila:
    jornada = repositorio.obtener_jornada(conexion, jornada_id)
    if jornada is None:
        raise ErrorOperacion("recurso_no_encontrado")
    return jornada


def listar_jornadas(conexion: Conexion, limite: int, offset: int) -> list[Fila]:
    return repositorio.listar_jornadas(conexion, limite, offset)


def crear_jornada(
    conexion: Conexion, precio_pagar_kg: Decimal, fecha_inicio: datetime | None
) -> Fila:
    fecha = hora_local(fecha_inicio) if fecha_inicio is not None else None
    return repositorio.crear_jornada(conexion, precio_pagar_kg, fecha)


def cerrar_jornada(conexion: Conexion, jornada_id: int, fecha_fin: date) -> Fila:
    jornada = repositorio.bloquear_jornada(conexion, jornada_id)
    if jornada is None:
        raise ErrorOperacion("recurso_no_encontrado")
    if jornada["fecha_fin"] == fecha_fin:
        return jornada
    if jornada["fecha_fin"] is not None:
        raise ErrorOperacion("jornada_ya_cerrada")
    if fecha_fin < jornada["fecha_inicio"].date():
        raise ErrorOperacion("cierre_antes_del_inicio")
    return repositorio.actualizar_cierre(conexion, jornada_id, fecha_fin)
