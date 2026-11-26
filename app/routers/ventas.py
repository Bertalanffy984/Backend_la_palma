from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.dependencies.auth import EncargadoId, requerir_encargado
from app.dependencies.parametros import IdRuta, Limite, Offset, Sesion
from app.models.ventas import FiltrosVenta, TipoCafe
from app.schemas.ventas import RegistrarVenta, VentaRespuesta
from app.services import ventas as servicio

router = APIRouter(prefix="/ventas", tags=["Ventas"], dependencies=[Depends(requerir_encargado)])


@router.post("", response_model=VentaRespuesta, status_code=status.HTTP_201_CREATED)
def registrar_venta(venta: RegistrarVenta, encargado: EncargadoId, conexion: Sesion):
    return servicio.registrar_venta(
        conexion,
        fk_jornada=venta.fk_jornada,
        fk_encargado=encargado,
        fk_precio=venta.fk_precio,
        tipo_cafe=venta.tipo_cafe,
        fecha_venta=venta.fecha_venta,
        peso_cafe=venta.peso_cafe,
    )


@router.get("", response_model=list[VentaRespuesta])
def listar_ventas(
    conexion: Sesion,
    fk_jornada: Annotated[int | None, Query(gt=0, le=2_147_483_647)] = None,
    fk_compradora: Annotated[int | None, Query(gt=0, le=2_147_483_647)] = None,
    tipo_cafe: TipoCafe | None = None,
    desde: date | None = None,
    hasta: date | None = None,
    limite: Limite = 50,
    offset: Offset = 0,
):
    filtros = FiltrosVenta(fk_jornada, fk_compradora, tipo_cafe, desde, hasta)
    return servicio.listar_ventas(conexion, filtros, limite, offset)


@router.get("/{venta_id}", response_model=VentaRespuesta)
def obtener_venta(venta_id: IdRuta, conexion: Sesion):
    return servicio.obtener_venta(conexion, venta_id)
