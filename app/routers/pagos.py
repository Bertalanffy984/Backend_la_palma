from fastapi import APIRouter, Depends, status

from app.dependencies.auth import EncargadoId, requerir_encargado
from app.dependencies.parametros import IdRuta, Limite, Offset, Sesion
from app.schemas.pagos import ConfirmacionRespuesta, ConfirmarPago, PagoRespuesta
from app.services import pagos as servicio

router = APIRouter(tags=["Pagos"], dependencies=[Depends(requerir_encargado)])


@router.get("/jornadas/{jornada_id}/pagos", response_model=list[PagoRespuesta])
def listar_pagos(jornada_id: IdRuta, conexion: Sesion, limite: Limite = 50, offset: Offset = 0):
    return servicio.listar_pagos(conexion, jornada_id, limite, offset)


@router.post("/jornadas/{jornada_id}/liquidar", status_code=status.HTTP_204_NO_CONTENT)
def liquidar_jornada(jornada_id: IdRuta, conexion: Sesion) -> None:
    servicio.liquidar_jornada(conexion, jornada_id)


@router.post("/pagos/{pago_id}/confirmar", response_model=ConfirmacionRespuesta)
def confirmar_pago(pago_id: IdRuta, datos: ConfirmarPago, encargado: EncargadoId, conexion: Sesion):
    resultado = servicio.confirmar_pago(
        conexion, pago_id, encargado, datos.kg_vistos, datos.importe_visto
    )
    return ConfirmacionRespuesta(resultado=resultado)
