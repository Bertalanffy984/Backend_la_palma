from decimal import Decimal

from pydantic import BaseModel

from app.models.ventas import TipoCafe


class ResumenVentas(BaseModel):
    fk_jornada: int
    fk_compradora: int
    nombre_compradora: str
    tipo_cafe: TipoCafe
    numero_ventas: int
    kg_vendidos: Decimal
    ingresos: Decimal | None
