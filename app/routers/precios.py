from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.dependencies.auth import requerir_encargado
from app.dependencies.parametros import IdRuta, Limite, Offset, Sesion
from app.models.precios import Precio
from app.schemas.precios import PrecioRespuesta, RegistrarPrecio
from app.services import precios as servicio

router = APIRouter(prefix="/precios", tags=["Precios"], dependencies=[Depends(requerir_encargado)])


@router.get("", response_model=list[PrecioRespuesta])
def listar_precios(
    conexion: Sesion,
    fk_compradora: Annotated[int | None, Query(gt=0, le=2_147_483_647)] = None,
    desde: date | None = None,
    hasta: date | None = None,
    limite: Limite = 50,
    offset: Offset = 0,
) -> list[Precio]:
    return servicio.listar_precios(conexion, fk_compradora, desde, hasta, limite, offset)


@router.post("", response_model=PrecioRespuesta, status_code=status.HTTP_201_CREATED)
def registrar_precio(datos: RegistrarPrecio, conexion: Sesion) -> Precio:
    return servicio.registrar_precio(
        conexion,
        datos.fk_compradora,
        datos.fecha,
        datos.precio_carga_seco,
        datos.precio_carga_mojado,
    )


@router.get("/{precio_id}", response_model=PrecioRespuesta)
def obtener_precio(precio_id: IdRuta, conexion: Sesion) -> Precio:
    return servicio.obtener_precio(conexion, precio_id)


@router.delete("/{precio_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_precio(precio_id: IdRuta, conexion: Sesion) -> None:
    servicio.eliminar_precio(conexion, precio_id)
