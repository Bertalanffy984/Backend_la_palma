from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.dependencies.auth import requerir_encargado
from app.dependencies.parametros import Limite, Offset, Sesion
from app.models.ventas import TipoCafe
from app.repositories.reportes_ventas import ventas_por_jornada_y_compradora
from app.schemas.reportes_ventas import ResumenVentas

router = APIRouter(
    prefix="/reportes", tags=["Reportes"], dependencies=[Depends(requerir_encargado)]
)


@router.get("/ventas", response_model=list[ResumenVentas])
def reporte_ventas(
    conexion: Sesion,
    fk_jornada: Annotated[int | None, Query(gt=0, le=2_147_483_647)] = None,
    fk_compradora: Annotated[int | None, Query(gt=0, le=2_147_483_647)] = None,
    tipo_cafe: TipoCafe | None = None,
    limite: Limite = 50,
    offset: Offset = 0,
):
    return ventas_por_jornada_y_compradora(
        conexion,
        fk_jornada=fk_jornada,
        fk_compradora=fk_compradora,
        tipo_cafe=tipo_cafe,
        limite=limite,
        offset=offset,
    )
