from typing import Annotated, Any

from fastapi import APIRouter, Depends, Path
from psycopg import Connection

from app.dependencies.auth import obtener_cuenta_actual
from app.dependencies.database import get_postgres
from app.repositories.sincronizacion import consultar_estado
from app.schemas.sincronizacion import EstadoSincronizacion
from app.utils.errores_http import error_http

router = APIRouter(tags=["sincronización"])


@router.get(
    "/jornadas/{id_jornada}/sincronizacion",
    dependencies=[Depends(obtener_cuenta_actual)],
)
def estado_jornada(
    id_jornada: Annotated[int, Path(ge=1, le=2147483647)],
    connection: Annotated[Connection[dict[str, Any]], Depends(get_postgres, scope="function")],
) -> EstadoSincronizacion:
    estado = consultar_estado(connection, id_jornada)
    if estado is None:
        raise error_http("recurso_no_encontrado")
    return EstadoSincronizacion.model_validate(estado)
