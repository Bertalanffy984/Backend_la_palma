from datetime import date
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from app.models.ventas import TipoCafe

Identificador = Annotated[int, Field(gt=0, le=2_147_483_647)]
PesoCafe = Annotated[Decimal, Field(gt=0, max_digits=12, decimal_places=3)]


class RegistrarVenta(BaseModel):
    model_config = ConfigDict(extra="forbid")

    fk_jornada: Identificador
    fk_precio: Identificador
    tipo_cafe: TipoCafe
    fecha_venta: date
    peso_cafe: PesoCafe


class VentaRespuesta(BaseModel):
    id: int
    fk_jornada: int
    fk_encargado: int
    nombre_encargado: str | None = None
    fk_precio: int
    fk_compradora: int
    nombre_compradora: str
    tipo_cafe: TipoCafe
    fecha_venta: date
    peso_cafe: Decimal
    precio_carga: Decimal
    precio_kg_venta: Decimal | None
    cantidad_cargas: Decimal | None
    valor_total: Decimal | None
