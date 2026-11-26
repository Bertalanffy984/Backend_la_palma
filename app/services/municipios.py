from psycopg.errors import ForeignKeyViolation

from app.database.postgres import Conexion, Fila
from app.models.errores import ErrorOperacion
from app.repositories import municipios as repositorio


def obtener_municipio(conexion: Conexion, municipio_id: int) -> Fila:
    municipio = repositorio.obtener_municipio(conexion, municipio_id)
    if municipio is None:
        raise ErrorOperacion("recurso_no_encontrado")
    return municipio


def actualizar_municipio(conexion: Conexion, municipio_id: int, nombre: str) -> Fila:
    municipio = repositorio.actualizar_municipio(conexion, municipio_id, nombre)
    if municipio is None:
        raise ErrorOperacion("recurso_no_encontrado")
    return municipio


def eliminar_municipio(conexion: Conexion, municipio_id: int) -> None:
    try:
        eliminado = repositorio.eliminar_municipio(conexion, municipio_id)
    except ForeignKeyViolation as exc:
        raise ErrorOperacion("recurso_en_uso") from exc
    if not eliminado:
        raise ErrorOperacion("recurso_no_encontrado")
