from fastapi import APIRouter, Depends, status

from app.database.postgres import Fila
from app.dependencies.auth import requerir_encargado
from app.dependencies.parametros import IdRuta, Limite, Offset, Sesion
from app.repositories import municipios as repositorio
from app.schemas.municipios import MunicipioDatos, MunicipioRespuesta
from app.services import municipios as servicio

router = APIRouter(
    prefix="/municipios", tags=["Ubicaciones"], dependencies=[Depends(requerir_encargado)]
)


@router.get("", response_model=list[MunicipioRespuesta])
def listar_municipios(conexion: Sesion, limite: Limite = 50, offset: Offset = 0) -> list[Fila]:
    return repositorio.listar_municipios(conexion, limite, offset)


@router.get("/{municipio_id}", response_model=MunicipioRespuesta)
def obtener_municipio(municipio_id: IdRuta, conexion: Sesion) -> Fila:
    return servicio.obtener_municipio(conexion, municipio_id)


@router.post("", response_model=MunicipioRespuesta, status_code=status.HTTP_201_CREATED)
def crear_municipio(datos: MunicipioDatos, conexion: Sesion) -> Fila:
    return repositorio.crear_municipio(conexion, datos.nombre)


@router.patch("/{municipio_id}", response_model=MunicipioRespuesta)
def actualizar_municipio(municipio_id: IdRuta, datos: MunicipioDatos, conexion: Sesion) -> Fila:
    return servicio.actualizar_municipio(conexion, municipio_id, datos.nombre)


@router.delete("/{municipio_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_municipio(municipio_id: IdRuta, conexion: Sesion) -> None:
    servicio.eliminar_municipio(conexion, municipio_id)
