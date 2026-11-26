from collections.abc import Iterator
from contextlib import contextmanager

from psycopg import DataError
from psycopg.errors import (
    CheckViolation,
    ForeignKeyViolation,
    InsufficientPrivilege,
    InvalidParameterValue,
    UniqueViolation,
)

from app.database.postgres import Conexion, Fila
from app.models.errores import ErrorOperacion
from app.repositories import usuarios as repositorio
from app.security import generar_hash

_CONFLICTOS = {
    "cuenta_aplicacion_usuario_key": "usuario_duplicado",
    "cuenta_aplicacion_fk_encargado_key": "encargado_ya_asociado",
    "encargado_telefono_key": "telefono_duplicado",
}


@contextmanager
def _traducir_errores() -> Iterator[None]:
    try:
        yield
    except UniqueViolation as exc:
        clave = _CONFLICTOS.get(exc.diag.constraint_name)
        if clave is None:
            raise
        raise ErrorOperacion(clave) from exc
    except ForeignKeyViolation as exc:
        raise ErrorOperacion("recurso_no_encontrado") from exc
    except InsufficientPrivilege as exc:
        raise ErrorOperacion("acceso_denegado") from exc
    except (CheckViolation, DataError, InvalidParameterValue) as exc:
        raise ErrorOperacion("entrada_invalida") from exc


def obtener_usuario(conexion: Conexion, id_cuenta: int) -> Fila:
    cuenta = repositorio.obtener_usuario(conexion, id_cuenta)
    if cuenta is None:
        raise ErrorOperacion("recurso_no_encontrado")
    return cuenta


def crear_usuario(
    conexion: Conexion,
    admin_id: int,
    usuario: str,
    contrasena: str,
    encargado_id: int | None,
    perfil: dict[str, str | None],
) -> Fila:
    contrasena_hash = generar_hash(contrasena)
    with _traducir_errores():
        id_cuenta = repositorio.crear_usuario(
            conexion, admin_id, usuario, contrasena_hash, encargado_id, **perfil
        )
    return obtener_usuario(conexion, id_cuenta)


def editar_usuario(
    conexion: Conexion,
    admin_id: int,
    id_cuenta: int,
    usuario: str | None,
    contrasena: str | None,
    activo: bool | None,
) -> Fila:
    contrasena_hash = generar_hash(contrasena) if contrasena is not None else None
    with _traducir_errores():
        actualizada = repositorio.editar_usuario(
            conexion, admin_id, id_cuenta, usuario, contrasena_hash, activo
        )
    if not actualizada:
        raise ErrorOperacion("recurso_no_encontrado")
    return obtener_usuario(conexion, id_cuenta)
