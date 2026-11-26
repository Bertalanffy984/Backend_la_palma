from datetime import date
from decimal import Decimal
from typing import Any

from psycopg import Connection
from psycopg.errors import ForeignKeyViolation

from app.models.errores import ErrorOperacion
from app.models.precios import Precio
from app.repositories import precios as repositorio


def listar_precios(
    conexion: Connection[dict[str, Any]],
    compradora_id: int | None,
    desde: date | None,
    hasta: date | None,
    limite: int,
    offset: int,
) -> list[Precio]:
    if desde is not None and hasta is not None and desde > hasta:
        raise ErrorOperacion("entrada_invalida")
    return repositorio.listar_precios(conexion, compradora_id, desde, hasta, limite, offset)


def obtener_precio(conexion: Connection[dict[str, Any]], precio_id: int) -> Precio:
    precio = repositorio.obtener_precio(conexion, precio_id)
    if precio is None:
        raise ErrorOperacion("recurso_no_encontrado")
    return precio


def registrar_precio(
    conexion: Connection[dict[str, Any]],
    compradora_id: int,
    fecha: date,
    precio_seco: Decimal,
    precio_mojado: Decimal,
) -> Precio:
    try:
        return repositorio.registrar_precio(
            conexion, compradora_id, fecha, precio_seco, precio_mojado
        )
    except ForeignKeyViolation as exc:
        raise ErrorOperacion("recurso_no_encontrado") from exc


def eliminar_precio(conexion: Connection[dict[str, Any]], precio_id: int) -> None:
    try:
        eliminado = repositorio.eliminar_precio(conexion, precio_id)
    except ForeignKeyViolation as exc:
        raise ErrorOperacion("recurso_en_uso") from exc
    if not eliminado:
        raise ErrorOperacion("recurso_no_encontrado")
