from typing import Annotated, Self

from pydantic import BaseModel, StringConstraints, model_validator

from app.schemas.comunes import Identificador, Solicitud, ValidarTextoPostgres

NombreVereda = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=200),
    ValidarTextoPostgres,
]


class VeredaNueva(Solicitud):
    nombre: NombreVereda
    fk_municipio: Identificador


class CambiosVereda(Solicitud):
    nombre: NombreVereda | None = None
    fk_municipio: Identificador | None = None

    @model_validator(mode="after")
    def validar_cambios(self) -> Self:
        if not self.model_fields_set:
            raise ValueError("Envía al menos un campo para actualizar.")
        if any(getattr(self, campo) is None for campo in self.model_fields_set):
            raise ValueError("Los campos enviados deben tener un valor.")
        return self


class VeredaRespuesta(BaseModel):
    id: int
    nombre: str
    fk_municipio: int
    municipio: str
