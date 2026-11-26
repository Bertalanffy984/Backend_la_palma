from typing import Annotated, Any

from fastapi import APIRouter, Depends, Query
from psycopg import Connection
from pydantic import AwareDatetime

from app.dependencies.auth import requerir_administrador
from app.dependencies.database import get_postgres
from app.models.auditoria import FiltrosPesaje
from app.schemas.auditoria import PaginaPesajesAuditados, PesajeAuditado
from app.services.auditoria import IntervaloAuditoriaInvalido, consultar_pesajes
from app.utils.errores_http import error_http

router = APIRouter(prefix="/auditoria", tags=["Auditoría"])


@router.get(
    "/pesajes",
    response_model=PaginaPesajesAuditados,
    dependencies=[Depends(requerir_administrador)],
)
def historial_pesajes(
    conexion: Annotated[Connection[dict[str, Any]], Depends(get_postgres, scope="function")],
    id_jornada: Annotated[int | None, Query(ge=1, le=2_147_483_647)] = None,
    id_encargado: Annotated[int | None, Query(ge=1, le=2_147_483_647)] = None,
    desde: Annotated[AwareDatetime | None, Query(description="Fecha del cambio, inclusiva")] = None,
    hasta: Annotated[AwareDatetime | None, Query(description="Fecha del cambio, exclusiva")] = None,
    pagina: Annotated[int, Query(ge=1, le=2_147_483_647)] = 1,
    por_pagina: Annotated[int, Query(ge=1, le=100)] = 25,
) -> PaginaPesajesAuditados:
    filtros = FiltrosPesaje(id_jornada, id_encargado, desde, hasta, pagina, por_pagina)
    try:
        registros, hay_mas = consultar_pesajes(conexion, filtros)
    except IntervaloAuditoriaInvalido as error:
        raise error_http("entrada_invalida") from error

    return PaginaPesajesAuditados(
        resultados=[PesajeAuditado.model_validate(registro) for registro in registros],
        pagina=pagina,
        por_pagina=por_pagina,
        hay_mas=hay_mas,
    )
