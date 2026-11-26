from datetime import date
from decimal import Decimal
from typing import Any

from psycopg.errors import CheckViolation, ForeignKeyViolation, NoDataFound, NumericValueOutOfRange

from app.database.postgres import Conexion
from app.models.errores import ErrorOperacion
from app.models.ventas import FiltrosVenta, TipoCafe
from app.repositories import ventas as repositorio


def registrar_venta(
    conexion: Conexion,
    *,
    fk_jornada: int,
    fk_encargado: int,
    fk_precio: int,
    tipo_cafe: TipoCafe,
    fecha_venta: date,
    peso_cafe: Decimal,
) -> dict[str, Any]:
    try:
        venta_id = repositorio.insertar_venta(
            conexion,
            fk_jornada=fk_jornada,
            fk_encargado=fk_encargado,
            fk_precio=fk_precio,
            tipo_cafe=tipo_cafe,
            fecha_venta=fecha_venta,
            peso_cafe=peso_cafe,
        )
    except (ForeignKeyViolation, NoDataFound) as error:
        raise ErrorOperacion("recurso_no_encontrado") from error
    except (CheckViolation, NumericValueOutOfRange) as error:
        raise ErrorOperacion("operacion_invalida") from error
    return obtener_venta(conexion, venta_id)


def obtener_venta(conexion: Conexion, venta_id: int) -> dict[str, Any]:
    venta = repositorio.obtener_venta(conexion, venta_id)
    if venta is None:
        raise ErrorOperacion("recurso_no_encontrado")
    return venta


def listar_ventas(
    conexion: Conexion, filtros: FiltrosVenta, limite: int, offset: int
) -> list[dict[str, Any]]:
    if filtros.desde is not None and filtros.hasta is not None and filtros.desde > filtros.hasta:
        raise ErrorOperacion("entrada_invalida")
    return repositorio.listar_ventas(conexion, filtros, limite, offset)
