from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(frozen=True, slots=True)
class Precio:
    id: int
    fk_compradora: int
    fecha: date
    precio_carga_seco: Decimal
    precio_carga_mojado: Decimal
