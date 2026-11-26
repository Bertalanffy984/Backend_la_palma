from datetime import datetime

from pydantic import BaseModel


class EstadoSincronizacion(BaseModel):
    id_jornada: int
    revision: int
    revision_sincronizada: int
    sincronizado: bool
    intentos: int
    proximo_intento: datetime | None
    ultimo_error: str | None
