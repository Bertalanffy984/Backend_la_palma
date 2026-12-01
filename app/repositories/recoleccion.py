from datetime import datetime
from decimal import Decimal

from app.database.postgres import Conexion, Fila
from app.models.pesajes import Pesaje


def buscar_participacion(conexion: Conexion, jornada_id: int, trabajador_id: int) -> bool:
    return (
        conexion.execute(
            """
        SELECT id
        FROM cafetero.trabajador_participar_jornada
        WHERE fk_jornada = %s AND fk_trabajador = %s
        LIMIT 1
        """,
            (jornada_id, trabajador_id),
        ).fetchone()
        is not None
    )


def inscribir_participante(
    conexion: Conexion,
    jornada_id: int,
    trabajador_id: int,
    fecha_contratacion: datetime | None,
) -> Fila:
    fila = conexion.execute(
        """
        INSERT INTO cafetero.trabajador_participar_jornada
            (fk_jornada, fk_trabajador, fecha_contratacion)
        VALUES (%s, %s, coalesce(%s::timestamp, localtimestamp))
        RETURNING id, fk_jornada, fk_trabajador, fecha_contratacion
        """,
        (jornada_id, trabajador_id, fecha_contratacion),
    ).fetchone()
    if fila is None:
        raise RuntimeError("La nueva participación no devolvió un registro")
    return fila


def listar_pesajes(conexion: Conexion, jornada_id: int, limite: int, offset: int) -> list[Pesaje]:
    filas = conexion.execute(
        """
        SELECT p.fk_participacion, p.fecha_hora_pesaje, p.kg_recolectados, p.cobrado, p.activo
        FROM cafetero.recoleccion_diaria AS p
        JOIN cafetero.trabajador_participar_jornada AS t ON t.id = p.fk_participacion
        WHERE t.fk_jornada = %s
        ORDER BY p.fecha_hora_pesaje DESC, p.fk_participacion
        LIMIT %s OFFSET %s
        """,
        (jornada_id, limite, offset),
    ).fetchall()
    return [Pesaje(**fila) for fila in filas]


def obtener_pesaje(conexion: Conexion, participacion_id: int, fecha: datetime) -> Pesaje:
    fila = conexion.execute(
        """
        SELECT fk_participacion, fecha_hora_pesaje, kg_recolectados, cobrado, activo
        FROM cafetero.recoleccion_diaria
        WHERE fk_participacion = %s AND fecha_hora_pesaje = %s
        """,
        (participacion_id, fecha),
    ).fetchone()
    if fila is None:
        raise RuntimeError("El procedimiento no dejó el pesaje solicitado")
    return Pesaje(**fila)


def registrar_pesaje(
    conexion: Conexion, participacion_id: int, fecha: datetime, kg: Decimal, encargado_id: int
) -> Pesaje:
    conexion.execute(
        "CALL cafetero.registrar_pesaje(%s::integer, %s::timestamp, %s::numeric, %s::integer)",
        (participacion_id, fecha, kg, encargado_id),
    )
    return obtener_pesaje(conexion, participacion_id, fecha)


def corregir_pesaje(
    conexion: Conexion, participacion_id: int, fecha: datetime, kg: Decimal, encargado_id: int
) -> Pesaje:
    conexion.execute(
        "CALL cafetero.corregir_pesaje(%s::integer, %s::timestamp, %s::numeric, %s::integer)",
        (participacion_id, fecha, kg, encargado_id),
    )
    return obtener_pesaje(conexion, participacion_id, fecha)


def inactivar_pesaje(
    conexion: Conexion, participacion_id: int, fecha: datetime, encargado_id: int
) -> None:
    conexion.execute(
        "CALL cafetero.inactivar_pesaje(%s::integer, %s::timestamp, %s::integer)",
        (participacion_id, fecha, encargado_id),
    )


def reactivar_pesaje(
    conexion: Conexion, participacion_id: int, fecha: datetime, encargado_id: int
) -> Pesaje:
    conexion.execute(
        "CALL cafetero.reactivar_pesaje(%s::integer, %s::timestamp, %s::integer)",
        (participacion_id, fecha, encargado_id),
    )
    return obtener_pesaje(conexion, participacion_id, fecha)
