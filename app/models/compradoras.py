from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Compradora:
    id: int
    nombre_compradora: str
    telefono: str | None
