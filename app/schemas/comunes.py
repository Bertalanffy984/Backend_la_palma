from decimal import Decimal
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, Field

Kg = Annotated[Decimal, Field(gt=0, max_digits=12, decimal_places=3)]
Identificador = Annotated[int, Field(gt=0, le=2_147_483_647)]


def _validar_texto_postgres(texto: str) -> str:
    if "\x00" in texto:
        raise ValueError("El texto contiene un carácter nulo.")
    return texto


ValidarTextoPostgres = AfterValidator(_validar_texto_postgres)


class Solicitud(BaseModel):
    model_config = ConfigDict(extra="forbid")
