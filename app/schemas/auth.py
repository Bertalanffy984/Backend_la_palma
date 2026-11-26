from typing import Annotated, Literal

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    SecretStr,
    StringConstraints,
    TypeAdapter,
)

from app.models.auth import Rol
from app.schemas.comunes import ValidarTextoPostgres

NombreUsuario = Annotated[
    str,
    StringConstraints(strip_whitespace=True, to_lower=True, min_length=1, max_length=80),
    ValidarTextoPostgres,
]
validar_usuario = TypeAdapter(NombreUsuario)


def _validar_contrasena_utf8(contrasena: SecretStr) -> SecretStr:
    try:
        contrasena.get_secret_value().encode("utf-8")
    except UnicodeEncodeError:
        raise ValueError("La contraseña debe ser texto UTF-8 válido.") from None
    return contrasena


ValidarContrasenaUtf8 = AfterValidator(_validar_contrasena_utf8)


class Credenciales(BaseModel):
    model_config = ConfigDict(extra="forbid")

    usuario: NombreUsuario
    contrasena: Annotated[SecretStr, ValidarContrasenaUtf8]


class TokenAcceso(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"


class CuentaPublica(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    usuario: str
    rol: Rol
    fk_encargado: int | None
