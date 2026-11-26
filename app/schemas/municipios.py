from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

from app.schemas.comunes import ValidarTextoPostgres

NombreMunicipio = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=200),
    ValidarTextoPostgres,
]


class MunicipioDatos(BaseModel):
    model_config = ConfigDict(extra="forbid")

    nombre: NombreMunicipio


class MunicipioRespuesta(BaseModel):
    id: int
    nombre: str
