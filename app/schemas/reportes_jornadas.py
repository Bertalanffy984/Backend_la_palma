from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field


class Totales(BaseModel):
    kg_activos: Decimal
    kg_por_cobrar: Decimal
    pagado_cop: Decimal
    liquidado_pendiente_cop: Decimal


class TotalesJornada(Totales):
    inscripciones: int


class ParticipanteResumen(Totales):
    id_participacion: int
    id_trabajador: int
    nombre: str
    asistencia: Literal["presente", "inscrito sin pesajes", "ausente"]


class ResumenJornada(BaseModel):
    id: int = Field(alias="_id")
    fecha_inicio: datetime
    fecha_fin: date | None
    precio_pagar_kg: Decimal
    participantes: list[ParticipanteResumen]
    totales: TotalesJornada
    puede_liquidar: bool
