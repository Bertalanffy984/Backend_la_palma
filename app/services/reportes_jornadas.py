from app.database.postgres import Conexion, Fila
from app.models.errores import ErrorOperacion
from app.repositories import reportes_jornadas as repositorio


def obtener_resumen(conexion: Conexion, jornada_id: int) -> Fila:
    resumen = repositorio.obtener_resumen(conexion, jornada_id)
    if resumen is None:
        raise ErrorOperacion("recurso_no_encontrado")
    return resumen
