from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Trabajador:
    id: int
    documento: str
    nombre_1: str
    nombre_2: str | None
    apellido_1: str
    apellido_2: str | None
    telefono: str | None
    fk_vereda: int
    vereda: str
    fk_municipio: int
    municipio: str
