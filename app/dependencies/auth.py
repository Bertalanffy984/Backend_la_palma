from typing import Annotated, Any

from fastapi import Depends, Security
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import InvalidTokenError
from psycopg import Connection

from app.config import Settings
from app.dependencies.database import get_postgres, get_settings
from app.models.auth import Cuenta, Rol
from app.repositories.auth import buscar_cuenta
from app.security import leer_token
from app.utils.errores_http import error_http

_bearer = HTTPBearer(auto_error=False)


def sesion_autenticada(
    credencial: Annotated[HTTPAuthorizationCredentials | None, Security(_bearer)],
    config: Annotated[Settings, Depends(get_settings)],
) -> tuple[int, int]:
    if credencial is None:
        raise error_http("token_invalido")
    try:
        return leer_token(credencial.credentials, config.jwt_secret.get_secret_value())
    except InvalidTokenError as error:
        raise error_http("token_invalido") from error


def obtener_cuenta_actual(
    sesion: Annotated[tuple[int, int], Depends(sesion_autenticada)],
    conexion: Annotated[Connection[dict[str, Any]], Depends(get_postgres, scope="function")],
) -> Cuenta:
    id_cuenta, version_sesion = sesion
    cuenta = buscar_cuenta(conexion, id_cuenta)
    if cuenta is None or not cuenta.activo or cuenta.version_sesion != version_sesion:
        raise error_http("token_invalido")
    return cuenta


def requerir_encargado(cuenta: Annotated[Cuenta, Depends(obtener_cuenta_actual)]) -> Cuenta:
    if cuenta.rol != Rol.ENCARGADO or cuenta.fk_encargado is None:
        raise error_http("acceso_denegado")
    return cuenta


def id_encargado_actual(cuenta: Annotated[Cuenta, Depends(requerir_encargado)]) -> int:
    if cuenta.fk_encargado is None:
        raise error_http("acceso_denegado")
    return cuenta.fk_encargado


EncargadoId = Annotated[int, Depends(id_encargado_actual)]


def requerir_administrador(cuenta: Annotated[Cuenta, Depends(obtener_cuenta_actual)]) -> Cuenta:
    if cuenta.rol != Rol.ADMINISTRADOR:
        raise error_http("acceso_denegado")
    return cuenta
