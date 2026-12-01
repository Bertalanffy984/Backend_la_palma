from datetime import date, datetime
from decimal import Decimal

from app.database.postgres import Conexion, Fila


def listar_jornadas(conexion: Conexion, limite: int, offset: int) -> list[Fila]:
    return conexion.execute(
        """
        SELECT id, fecha_inicio, fecha_fin, precio_pagar_kg
        FROM cafetero.jornada_recoleccion
        ORDER BY fecha_inicio DESC, id DESC
        LIMIT %s OFFSET %s
        """,
        (limite, offset),
    ).fetchall()


def obtener_jornada(conexion: Conexion, jornada_id: int) -> Fila | None:
    return conexion.execute(
        """
        SELECT id, fecha_inicio, fecha_fin, precio_pagar_kg
        FROM cafetero.jornada_recoleccion
        WHERE id = %s
        """,
        (jornada_id,),
    ).fetchone()


def crear_jornada(
    conexion: Conexion, precio_pagar_kg: Decimal, fecha_inicio: datetime | None
) -> Fila:
    fila = conexion.execute(
        """
        INSERT INTO cafetero.jornada_recoleccion (fecha_inicio, precio_pagar_kg)
        VALUES (coalesce(%s::timestamp, localtimestamp), %s)
        RETURNING id, fecha_inicio, fecha_fin, precio_pagar_kg
        """,
        (fecha_inicio, precio_pagar_kg),
    ).fetchone()
    if fila is None:
        raise RuntimeError("La nueva jornada no devolvió un registro")
    return fila


def bloquear_jornada(conexion: Conexion, jornada_id: int) -> Fila | None:
    return conexion.execute(
        """
        SELECT id, fecha_inicio, fecha_fin, precio_pagar_kg
        FROM cafetero.jornada_recoleccion
        WHERE id = %s
        FOR NO KEY UPDATE
        """,
        (jornada_id,),
    ).fetchone()


def bloquear_jornada_por_participacion(conexion: Conexion, participacion_id: int) -> Fila | None:
    return conexion.execute(
        """
        SELECT j.id, j.fecha_inicio, j.fecha_fin, j.precio_pagar_kg
        FROM cafetero.jornada_recoleccion AS j
        JOIN cafetero.trabajador_participar_jornada AS p ON p.fk_jornada = j.id
        WHERE p.id = %s
        FOR UPDATE OF j
        """,
        (participacion_id,),
    ).fetchone()


def actualizar_cierre(conexion: Conexion, jornada_id: int, fecha_fin: date) -> Fila:
    fila = conexion.execute(
        """
        UPDATE cafetero.jornada_recoleccion
        SET fecha_fin = %s
        WHERE id = %s
        RETURNING id, fecha_inicio, fecha_fin, precio_pagar_kg
        """,
        (fecha_fin, jornada_id),
    ).fetchone()
    if fila is None:
        raise RuntimeError("La jornada bloqueada no se encontró al cerrar")
    return fila
