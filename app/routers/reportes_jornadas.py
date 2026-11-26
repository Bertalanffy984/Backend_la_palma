from fastapi import APIRouter, Depends

from app.dependencies.auth import requerir_encargado
from app.dependencies.parametros import IdRuta, Sesion
from app.schemas.reportes_jornadas import ResumenJornada
from app.services import reportes_jornadas as servicio

router = APIRouter(tags=["Reportes"], dependencies=[Depends(requerir_encargado)])


@router.get("/jornadas/{jornada_id}/resumen", response_model=ResumenJornada)
def obtener_resumen(jornada_id: IdRuta, conexion: Sesion):
    return servicio.obtener_resumen(conexion, jornada_id)
