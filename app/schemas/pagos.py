from datetime import datetime
from decimal import Decimal
from typing import Annotated, Literal

from pydantic import BaseModel, Field

from app.models.pagos import ResultadoConfirmacion
from app.schemas.comunes import Kg, Solicitud

Importe = Annotated[Decimal, Field(gt=0, max_digits=16, decimal_places=2)]


class ConfirmarPago(Solicitud):
    kg_vistos: Kg
    importe_visto: Importe


class PagoRespuesta(BaseModel):
    id_pago: int
    fk_jornada: int
    fk_trabajador: int
    trabajador: str
    total_kg_recolectados: Decimal
    total_pagar: Decimal
    estado_pago: Literal["pendiente", "pagado"]
    fecha_pago: datetime | None
    fk_encargado: int | None
    encargado: str | None


class ConfirmacionRespuesta(BaseModel):
    resultado: ResultadoConfirmacion
