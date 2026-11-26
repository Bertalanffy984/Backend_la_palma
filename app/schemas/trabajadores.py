from typing import Annotated, Self

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

from app.schemas.comunes import ValidarTextoPostgres

Documento = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=25), ValidarTextoPostgres
]
Nombre = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=200),
    ValidarTextoPostgres,
]
Telefono = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=25), ValidarTextoPostgres
]
Identificador = Annotated[int, Field(gt=0, le=2_147_483_647)]


class TrabajadorNuevo(BaseModel):
    model_config = ConfigDict(extra="forbid")

    documento: Documento
    nombre_1: Nombre
    nombre_2: Nombre | None = None
    apellido_1: Nombre
    apellido_2: Nombre | None = None
    telefono: Telefono | None = None
    fk_vereda: Identificador


class CambiosTrabajador(BaseModel):
    model_config = ConfigDict(extra="forbid")

    documento: Documento | None = None
    nombre_1: Nombre | None = None
    nombre_2: Nombre | None = None
    apellido_1: Nombre | None = None
    apellido_2: Nombre | None = None
    telefono: Telefono | None = None
    fk_vereda: Identificador | None = None

    @model_validator(mode="after")
    def validar_cambios(self) -> Self:
        if not self.model_fields_set:
            raise ValueError("Envía al menos un campo para actualizar.")
        campos_obligatorios = {"documento", "nombre_1", "apellido_1", "fk_vereda"}
        if any(
            getattr(self, campo) is None for campo in campos_obligatorios & self.model_fields_set
        ):
            raise ValueError("Los campos obligatorios deben tener un valor.")
        return self


class TrabajadorRespuesta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    documento: str
    nombre_1: str
    nombre_2: str | None
    apellido_1: str
    apellido_2: str | None
    telefono: str | None
    fk_vereda: int
    vereda: str
    fk_municipio: int
    municipio: str
