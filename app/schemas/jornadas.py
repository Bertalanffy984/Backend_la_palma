from datetime import date, datetime
from decimal import Decimal
from typing import Annotated, Literal

from pydantic import BaseModel, Field, computed_field

from app.schemas.comunes import Solicitud

Tarifa = Annotated[Decimal, Field(gt=0, max_digits=12, decimal_places=2)]


class CrearJornada(Solicitud):
    precio_pagar_kg: Tarifa
    fecha_inicio: datetime | None = None


class CerrarJornada(Solicitud):
    fecha_fin: date


class JornadaRespuesta(BaseModel):
    id: int
    fecha_inicio: datetime
    fecha_fin: date | None
    precio_pagar_kg: Decimal

    @computed_field
    @property
    def estado(self) -> Literal["abierta", "cerrada"]:
        return "abierta" if self.fecha_fin is None else "cerrada"
