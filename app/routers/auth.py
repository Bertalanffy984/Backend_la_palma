from typing import Annotated, Any

from fastapi import APIRouter, Depends, Response
from psycopg import Connection

from app.config import Settings
from app.dependencies.auth import obtener_cuenta_actual
from app.dependencies.database import get_postgres, get_settings
from app.models.auth import Cuenta
from app.schemas.auth import Credenciales, CuentaPublica, TokenAcceso
from app.services.auth import iniciar_sesion
from app.utils.errores_http import error_http

router = APIRouter(prefix="/auth", tags=["Autenticación"])


@router.post("/login", response_model=TokenAcceso)
def login(
    credenciales: Credenciales,
    respuesta: Response,
    conexion: Annotated[Connection[dict[str, Any]], Depends(get_postgres, scope="function")],
    config: Annotated[Settings, Depends(get_settings)],
) -> TokenAcceso:
    token = iniciar_sesion(
        conexion,
        credenciales.usuario,
        credenciales.contrasena.get_secret_value(),
        config.jwt_secret.get_secret_value(),
        config.jwt_expiration_minutes,
    )
    if token is None:
        raise error_http("credenciales_invalidas")
    respuesta.headers["Cache-Control"] = "no-store"
    return TokenAcceso(access_token=token)


@router.get("/me", response_model=CuentaPublica)
def cuenta_actual(cuenta: Annotated[Cuenta, Depends(obtener_cuenta_actual)]) -> CuentaPublica:
    return CuentaPublica.model_validate(cuenta)
