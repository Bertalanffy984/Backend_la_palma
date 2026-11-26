from typing import Any

from psycopg import Connection
from psycopg.errors import ForeignKeyViolation, UniqueViolation

from app.models.compradoras import Compradora
from app.models.errores import ErrorOperacion
from app.repositories import compradoras as repositorio


def obtener_compradora(conexion: Connection[dict[str, Any]], compradora_id: int) -> Compradora:
    compradora = repositorio.obtener_compradora(conexion, compradora_id)
    if compradora is None:
        raise ErrorOperacion("recurso_no_encontrado")
    return compradora


def crear_compradora(
    conexion: Connection[dict[str, Any]], nombre: str, telefono: str | None
) -> Compradora:
    try:
        return repositorio.crear_compradora(conexion, nombre, telefono)
    except UniqueViolation as exc:
        if exc.diag.constraint_name != "compradora_cafe_telefono_key":
            raise
        raise ErrorOperacion("telefono_duplicado") from exc


def actualizar_compradora(
    conexion: Connection[dict[str, Any]], compradora_id: int, nombre: str, telefono: str | None
) -> Compradora:
    try:
        compradora = repositorio.actualizar_compradora(conexion, compradora_id, nombre, telefono)
    except UniqueViolation as exc:
        if exc.diag.constraint_name != "compradora_cafe_telefono_key":
            raise
        raise ErrorOperacion("telefono_duplicado") from exc

    if compradora is None:
        raise ErrorOperacion("recurso_no_encontrado")
    return compradora


def eliminar_compradora(conexion: Connection[dict[str, Any]], compradora_id: int) -> None:
    try:
        eliminada = repositorio.eliminar_compradora(conexion, compradora_id)
    except ForeignKeyViolation as exc:
        raise ErrorOperacion("recurso_en_uso") from exc
    if not eliminada:
        raise ErrorOperacion("recurso_no_encontrado")
