from typing import Annotated, Self

from pydantic import BaseModel, Field, SecretStr, StringConstraints, model_validator

from app.schemas.auth import NombreUsuario, ValidarContrasenaUtf8
from app.schemas.comunes import Identificador, Solicitud, ValidarTextoPostgres
from app.security import LONGITUD_MAXIMA_CONTRASENA

NombreEncargado = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80), ValidarTextoPostgres
]
TelefonoEncargado = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=25), ValidarTextoPostgres
]
Contrasena = Annotated[
    SecretStr, Field(min_length=1, max_length=LONGITUD_MAXIMA_CONTRASENA), ValidarContrasenaUtf8
]


class NuevoEncargado(Solicitud):
    nombre_1: NombreEncargado
    apellido_1: NombreEncargado
    nombre_2: NombreEncargado | None = None
    apellido_2: NombreEncargado | None = None
    telefono: TelefonoEncargado | None = None


class NuevoUsuario(Solicitud):
    usuario: NombreUsuario
    contrasena: Contrasena
    encargado_id: Identificador | None = None
    encargado: NuevoEncargado | None = None

    @model_validator(mode="after")
    def validar_asociacion(self) -> Self:
        if (self.encargado_id is None) == (self.encargado is None):
            raise ValueError("Selecciona un encargado existente o indica los datos de uno nuevo.")
        return self


class CambiosUsuario(Solicitud):
    usuario: NombreUsuario | None = None
    contrasena: Contrasena | None = None
    activo: bool | None = None

    @model_validator(mode="after")
    def validar_cambios(self) -> Self:
        if not self.model_fields_set or any(
            getattr(self, campo) is None for campo in self.model_fields_set
        ):
            raise ValueError("Indica al menos un cambio y evita valores nulos.")
        return self


class EncargadoDisponible(BaseModel):
    id: int
    nombre_1: str
    nombre_2: str | None
    apellido_1: str
    apellido_2: str | None
    telefono: str | None


class UsuarioRespuesta(EncargadoDisponible):
    usuario: str
    activo: bool
    fk_encargado: int
