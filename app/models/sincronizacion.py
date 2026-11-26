from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass(frozen=True, slots=True)
class TareaSincronizacion:
    id_jornada: int
    revision: int
    intentos: int
    vencimiento: datetime
    resumen: dict[str, Any] | None
