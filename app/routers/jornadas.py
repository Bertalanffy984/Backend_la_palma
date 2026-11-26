from fastapi import APIRouter, Depends, status

from app.dependencies.auth import requerir_encargado
from app.dependencies.parametros import IdRuta, Limite, Offset, Sesion
from app.schemas.jornadas import CerrarJornada, CrearJornada, JornadaRespuesta
from app.services import jornadas as servicio

router = APIRouter(tags=["Jornadas"], dependencies=[Depends(requerir_encargado)])


@router.get("/jornadas", response_model=list[JornadaRespuesta])
def listar_jornadas(conexion: Sesion, limite: Limite = 50, offset: Offset = 0):
    return servicio.listar_jornadas(conexion, limite, offset)


@router.post("/jornadas", response_model=JornadaRespuesta, status_code=status.HTTP_201_CREATED)
def crear_jornada(datos: CrearJornada, conexion: Sesion):
    return servicio.crear_jornada(conexion, datos.precio_pagar_kg, datos.fecha_inicio)


@router.get("/jornadas/{jornada_id}", response_model=JornadaRespuesta)
def obtener_jornada(jornada_id: IdRuta, conexion: Sesion):
    return servicio.obtener_jornada(conexion, jornada_id)


@router.patch("/jornadas/{jornada_id}/cierre", response_model=JornadaRespuesta)
def cerrar_jornada(jornada_id: IdRuta, datos: CerrarJornada, conexion: Sesion):
    return servicio.cerrar_jornada(conexion, jornada_id, datos.fecha_fin)
