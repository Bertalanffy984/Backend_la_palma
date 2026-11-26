from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict

from app.schemas.comunes import Identificador, Kg, Solicitud


class InscribirParticipante(Solicitud):
    fk_trabajador: Identificador
    fecha_contratacion: datetime | None = None


class CambiarPesaje(Solicitud):
    kg_recolectados: Kg


class RegistrarPesaje(CambiarPesaje):
    fecha_hora_pesaje: datetime


class ParticipacionRespuesta(BaseModel):
    id: int
    fk_trabajador: int
    fk_jornada: int
    fecha_contratacion: datetime


class PesajeRespuesta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    fk_participacion: int
    fecha_hora_pesaje: datetime
    kg_recolectados: Decimal
    cobrado: bool
    activo: bool
