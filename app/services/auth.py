from typing import Any

from psycopg import Connection

from app.repositories.auth import buscar_credenciales
from app.security import emitir_token, verificar_contrasena


def iniciar_sesion(
    conexion: Connection[dict[str, Any]],
    usuario: str,
    contrasena: str,
    secreto: str,
    minutos: int,
) -> str | None:
    credenciales = buscar_credenciales(conexion, usuario)
    if credenciales is None:
        verificar_contrasena(contrasena, None)
        return None

    cuenta, contrasena_hash = credenciales
    if not verificar_contrasena(contrasena, contrasena_hash) or not cuenta.activo:
        return None
    return emitir_token(cuenta.id, secreto, minutos, version_sesion=cuenta.version_sesion)
