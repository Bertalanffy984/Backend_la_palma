from datetime import datetime

from fastapi import APIRouter, Depends, status

from app.dependencies.auth import EncargadoId, requerir_encargado
from app.dependencies.parametros import IdRuta, Limite, Offset, Sesion
from app.schemas.recoleccion import (
    CambiarPesaje,
    InscribirParticipante,
    ParticipacionRespuesta,
    PesajeRespuesta,
    RegistrarPesaje,
)
from app.services import recoleccion as servicio

router = APIRouter(tags=["Recolección"], dependencies=[Depends(requerir_encargado)])


@router.post(
    "/jornadas/{jornada_id}/participantes",
    response_model=ParticipacionRespuesta,
    status_code=status.HTTP_201_CREATED,
)
def inscribir_participante(jornada_id: IdRuta, datos: InscribirParticipante, conexion: Sesion):
    return servicio.inscribir_participante(
        conexion, jornada_id, datos.fk_trabajador, datos.fecha_contratacion
    )


@router.get("/jornadas/{jornada_id}/pesajes", response_model=list[PesajeRespuesta])
def listar_pesajes(jornada_id: IdRuta, conexion: Sesion, limite: Limite = 50, offset: Offset = 0):
    return servicio.listar_pesajes(conexion, jornada_id, limite, offset)


@router.post(
    "/participaciones/{participacion_id}/pesajes",
    response_model=PesajeRespuesta,
    status_code=status.HTTP_201_CREATED,
)
def registrar_pesaje(
    participacion_id: IdRuta, datos: RegistrarPesaje, encargado: EncargadoId, conexion: Sesion
):
    return servicio.registrar_pesaje(
        conexion, participacion_id, datos.fecha_hora_pesaje, datos.kg_recolectados, encargado
    )


@router.patch(
    "/participaciones/{participacion_id}/pesajes/{fecha_hora_pesaje}",
    response_model=PesajeRespuesta,
)
def corregir_pesaje(
    participacion_id: IdRuta,
    fecha_hora_pesaje: datetime,
    datos: CambiarPesaje,
    encargado: EncargadoId,
    conexion: Sesion,
):
    return servicio.corregir_pesaje(
        conexion, participacion_id, fecha_hora_pesaje, datos.kg_recolectados, encargado
    )


@router.delete(
    "/participaciones/{participacion_id}/pesajes/{fecha_hora_pesaje}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def inactivar_pesaje(
    participacion_id: IdRuta, fecha_hora_pesaje: datetime, encargado: EncargadoId, conexion: Sesion
) -> None:
    servicio.inactivar_pesaje(conexion, participacion_id, fecha_hora_pesaje, encargado)


@router.post(
    "/participaciones/{participacion_id}/pesajes/{fecha_hora_pesaje}/reactivar",
    response_model=PesajeRespuesta,
)
def reactivar_pesaje(
    participacion_id: IdRuta, fecha_hora_pesaje: datetime, encargado: EncargadoId, conexion: Sesion
):
    return servicio.reactivar_pesaje(conexion, participacion_id, fecha_hora_pesaje, encargado)
