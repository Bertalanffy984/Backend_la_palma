from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal


@dataclass(frozen=True, slots=True)
class RegistroPesaje:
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


@dataclass(frozen=True, slots=True)
class FiltrosPesaje:
    id_jornada: int | None
    id_encargado: int | None
    desde: datetime | None
    hasta: datetime | None
    pagina: int
    por_pagina: int
