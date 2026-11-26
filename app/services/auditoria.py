from typing import Any

from psycopg import Connection

from app.models.auditoria import FiltrosPesaje, RegistroPesaje
from app.repositories.auditoria import buscar_pesajes


class IntervaloAuditoriaInvalido(ValueError):
    pass


def consultar_pesajes(
    conexion: Connection[dict[str, Any]], filtros: FiltrosPesaje
) -> tuple[list[RegistroPesaje], bool]:
    if filtros.desde is not None and filtros.hasta is not None and filtros.desde >= filtros.hasta:
        raise IntervaloAuditoriaInvalido()

    registros = buscar_pesajes(conexion, filtros)
    return registros[: filtros.por_pagina], len(registros) > filtros.por_pagina
