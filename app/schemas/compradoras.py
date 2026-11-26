from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

from app.schemas.comunes import ValidarTextoPostgres

NombreCompradora = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=160),
    ValidarTextoPostgres,
]
Telefono = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=25), ValidarTextoPostgres
]


class CompradoraDatos(BaseModel):
    model_config = ConfigDict(extra="forbid")

    nombre_compradora: NombreCompradora
    telefono: Telefono | None = None


class CompradoraRespuesta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre_compradora: str
    telefono: str | None
