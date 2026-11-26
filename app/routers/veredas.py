from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.database.postgres import Fila
from app.dependencies.auth import requerir_encargado
from app.dependencies.parametros import IdRuta, Limite, Offset, Sesion
from app.repositories.veredas import listar_veredas as consultar_veredas
from app.schemas.veredas import CambiosVereda, VeredaNueva, VeredaRespuesta
from app.services import veredas as servicio

router = APIRouter(
    prefix="/veredas", tags=["Ubicaciones"], dependencies=[Depends(requerir_encargado)]
)


@router.get("", response_model=list[VeredaRespuesta])
def listar_veredas(
    conexion: Sesion,
    municipio_id: Annotated[int | None, Query(gt=0, le=2_147_483_647)] = None,
    limite: Limite = 50,
    offset: Offset = 0,
) -> list[Fila]:
    return consultar_veredas(conexion, municipio_id, limite, offset)


@router.post("", response_model=VeredaRespuesta, status_code=status.HTTP_201_CREATED)
def crear_vereda(datos: VeredaNueva, conexion: Sesion) -> Fila:
    return servicio.crear_vereda(conexion, datos.nombre, datos.fk_municipio)


@router.get("/{vereda_id}", response_model=VeredaRespuesta)
def obtener_vereda(vereda_id: IdRuta, conexion: Sesion) -> Fila:
    return servicio.obtener_vereda(conexion, vereda_id)


@router.patch("/{vereda_id}", response_model=VeredaRespuesta)
def actualizar_vereda(vereda_id: IdRuta, cambios: CambiosVereda, conexion: Sesion) -> Fila:
    return servicio.actualizar_vereda(conexion, vereda_id, cambios.nombre, cambios.fk_municipio)


@router.delete("/{vereda_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_vereda(vereda_id: IdRuta, conexion: Sesion) -> None:
    servicio.eliminar_vereda(conexion, vereda_id)
