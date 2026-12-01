from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class PesajeAuditado(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    operacion: str
    fk_participacion: int
    id_jornada: int | None
    fecha_hora_pesaje: datetime
    kg_anteriores: Decimal | None
    kg_nuevos: Decimal | None
    cobrado_anterior: bool | None
    cobrado_nuevo: bool | None
    activo_anterior: bool | None
    activo_nuevo: bool | None
    fk_encargado: int
    fecha_cambio: datetime
    nombre_encargado: str | None = None


class PaginaPesajesAuditados(BaseModel):
    resultados: list[PesajeAuditado]
    pagina: int
    por_pagina: int
    hay_mas: bool
