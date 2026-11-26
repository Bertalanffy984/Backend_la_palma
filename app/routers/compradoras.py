from fastapi import APIRouter, Depends, status

from app.dependencies.auth import requerir_encargado
from app.dependencies.parametros import IdRuta, Limite, Offset, Sesion
from app.models.compradoras import Compradora
from app.repositories.compradoras import listar_compradoras as consultar_compradoras
from app.schemas.compradoras import CompradoraDatos, CompradoraRespuesta
from app.services import compradoras as servicio

router = APIRouter(
    prefix="/compradoras", tags=["Compradoras"], dependencies=[Depends(requerir_encargado)]
)


@router.get("", response_model=list[CompradoraRespuesta])
def listar_compradoras(
    conexion: Sesion, limite: Limite = 50, offset: Offset = 0
) -> list[Compradora]:
    return consultar_compradoras(conexion, limite, offset)


@router.post("", response_model=CompradoraRespuesta, status_code=status.HTTP_201_CREATED)
def crear_compradora(datos: CompradoraDatos, conexion: Sesion) -> Compradora:
    return servicio.crear_compradora(conexion, datos.nombre_compradora, datos.telefono)


@router.get("/{compradora_id}", response_model=CompradoraRespuesta)
def obtener_compradora(compradora_id: IdRuta, conexion: Sesion) -> Compradora:
    return servicio.obtener_compradora(conexion, compradora_id)


@router.put("/{compradora_id}", response_model=CompradoraRespuesta)
def actualizar_compradora(
    compradora_id: IdRuta, datos: CompradoraDatos, conexion: Sesion
) -> Compradora:
    return servicio.actualizar_compradora(
        conexion, compradora_id, datos.nombre_compradora, datos.telefono
    )


@router.delete("/{compradora_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_compradora(compradora_id: IdRuta, conexion: Sesion) -> None:
    servicio.eliminar_compradora(conexion, compradora_id)
