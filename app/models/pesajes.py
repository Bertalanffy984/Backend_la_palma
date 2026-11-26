from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal


@dataclass(frozen=True, slots=True)
class Pesaje:
    fk_participacion: int
    fecha_hora_pesaje: datetime
    kg_recolectados: Decimal
    cobrado: bool
    activo: bool
