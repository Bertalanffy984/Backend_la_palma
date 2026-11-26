from dataclasses import dataclass
from datetime import date
from enum import StrEnum


class TipoCafe(StrEnum):
    SECO = "seco"
    MOJADO = "mojado"


@dataclass(frozen=True, slots=True)
class FiltrosVenta:
    fk_jornada: int | None = None
    fk_compradora: int | None = None
    tipo_cafe: TipoCafe | None = None
    desde: date | None = None
    hasta: date | None = None
