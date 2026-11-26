from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.dependencies.auth import requerir_encargado
from app.dependencies.parametros import IdRuta, Limite, Offset, Sesion
from app.repositories.trabajadores import listar
from app.schemas.trabajadores import (
    CambiosTrabajador,
    Documento,
    TrabajadorNuevo,
    TrabajadorRespuesta,
)
from app.services import trabajadores as servicio

router = APIRouter(
    prefix="/trabajadores", tags=["Trabajadores"], dependencies=[Depends(requerir_encargado)]
)

FiltroUbicacion = Annotated[int | None, Query(gt=0, le=2_147_483_647)]


@router.get("", response_model=list[TrabajadorRespuesta])
def listar_trabajadores(
    conexion: Sesion,
    documento: Annotated[Documento | None, Query()] = None,
    vereda_id: FiltroUbicacion = None,
    municipio_id: FiltroUbicacion = None,
    limite: Limite = 50,
    offset: Offset = 0,
):
    return listar(conexion, documento, vereda_id, municipio_id, limite, offset)


@router.post("", response_model=TrabajadorRespuesta, status_code=status.HTTP_201_CREATED)
def crear_trabajador(datos: TrabajadorNuevo, conexion: Sesion):
    return servicio.crear(conexion, datos.model_dump())


@router.get("/{trabajador_id}", response_model=TrabajadorRespuesta)
def consultar_trabajador(trabajador_id: IdRuta, conexion: Sesion):
    return servicio.consultar(conexion, trabajador_id)


@router.patch("/{trabajador_id}", response_model=TrabajadorRespuesta)
def actualizar_trabajador(trabajador_id: IdRuta, datos: CambiosTrabajador, conexion: Sesion):
    return servicio.actualizar(conexion, trabajador_id, datos.model_dump(exclude_unset=True))


@router.delete("/{trabajador_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_trabajador(trabajador_id: IdRuta, conexion: Sesion) -> None:
    servicio.eliminar(conexion, trabajador_id)
