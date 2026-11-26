from dataclasses import dataclass
from enum import StrEnum


class Rol(StrEnum):
    ENCARGADO = "encargado"
    ADMINISTRADOR = "administrador"


@dataclass(frozen=True, slots=True)
class Cuenta:
    id: int
    usuario: str
    rol: Rol
    fk_encargado: int | None
    activo: bool
    version_sesion: int = 0
