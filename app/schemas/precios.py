from datetime import date
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

PrecioCarga = Annotated[Decimal, Field(gt=0, max_digits=14, decimal_places=2)]


class RegistrarPrecio(BaseModel):
    model_config = ConfigDict(extra="forbid")

    fk_compradora: Annotated[int, Field(gt=0, le=2_147_483_647)]
    fecha: date
    precio_carga_seco: PrecioCarga
    precio_carga_mojado: PrecioCarga


class PrecioRespuesta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    fk_compradora: int
    fecha: date
    precio_carga_seco: Decimal
    precio_carga_mojado: Decimal
