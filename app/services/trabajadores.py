from typing import Any, NoReturn

from psycopg.errors import ForeignKeyViolation, UniqueViolation

from app.database.postgres import Conexion
from app.models.errores import ErrorOperacion
from app.models.trabajadores import Trabajador
from app.repositories import trabajadores as repositorio

_ERRORES_RESTRICCION = {
    "trabajador_documento_key": "documento_trabajador_duplicado",
    "trabajador_telefono_key": "telefono_trabajador_duplicado",
    "fk_trabajador_vereda": "vereda_no_encontrada",
}


def _rechazar_escritura(error: ForeignKeyViolation | UniqueViolation) -> NoReturn:
    clave = _ERRORES_RESTRICCION.get(error.diag.constraint_name)
    if clave is None:
        raise error
    raise ErrorOperacion(clave) from error


def consultar(conexion: Conexion, trabajador_id: int) -> Trabajador:
    trabajador = repositorio.consultar(conexion, trabajador_id)
    if trabajador is None:
        raise ErrorOperacion("recurso_no_encontrado")
    return trabajador


def crear(conexion: Conexion, datos: dict[str, Any]) -> Trabajador:
    try:
        trabajador_id = repositorio.crear(conexion, datos)
    except (UniqueViolation, ForeignKeyViolation) as error:
        _rechazar_escritura(error)
    return consultar(conexion, trabajador_id)


def actualizar(conexion: Conexion, trabajador_id: int, cambios: dict[str, Any]) -> Trabajador:
    try:
        actualizado = repositorio.actualizar(conexion, trabajador_id, cambios)
    except (UniqueViolation, ForeignKeyViolation) as error:
        _rechazar_escritura(error)
    if not actualizado:
        raise ErrorOperacion("recurso_no_encontrado")
    return consultar(conexion, trabajador_id)


def eliminar(conexion: Conexion, trabajador_id: int) -> None:
    try:
        eliminado = repositorio.eliminar(conexion, trabajador_id)
    except ForeignKeyViolation as error:
        raise ErrorOperacion("trabajador_en_uso") from error
    if not eliminado:
        raise ErrorOperacion("recurso_no_encontrado")
