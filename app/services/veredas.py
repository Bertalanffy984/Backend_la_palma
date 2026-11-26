from psycopg.errors import ForeignKeyViolation

from app.database.postgres import Conexion, Fila
from app.models.errores import ErrorOperacion
from app.repositories import veredas as repositorio


def obtener_vereda(conexion: Conexion, vereda_id: int) -> Fila:
    vereda = repositorio.obtener_vereda(conexion, vereda_id)
    if vereda is None:
        raise ErrorOperacion("recurso_no_encontrado")
    return vereda


def crear_vereda(conexion: Conexion, nombre: str, municipio_id: int) -> Fila:
    try:
        vereda_id = repositorio.crear_vereda(conexion, nombre, municipio_id)
    except ForeignKeyViolation as exc:
        raise ErrorOperacion("recurso_no_encontrado") from exc
    return obtener_vereda(conexion, vereda_id)


def actualizar_vereda(
    conexion: Conexion, vereda_id: int, nombre: str | None, municipio_id: int | None
) -> Fila:
    try:
        actualizada = repositorio.actualizar_vereda(conexion, vereda_id, nombre, municipio_id)
    except ForeignKeyViolation as exc:
        raise ErrorOperacion("recurso_no_encontrado") from exc
    if not actualizada:
        raise ErrorOperacion("recurso_no_encontrado")
    return obtener_vereda(conexion, vereda_id)


def eliminar_vereda(conexion: Conexion, vereda_id: int) -> None:
    try:
        eliminada = repositorio.eliminar_vereda(conexion, vereda_id)
    except ForeignKeyViolation as exc:
        raise ErrorOperacion("recurso_en_uso") from exc
    if not eliminada:
        raise ErrorOperacion("recurso_no_encontrado")
