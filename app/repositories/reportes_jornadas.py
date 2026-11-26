from app.database.postgres import Conexion, Fila


def obtener_resumen(conexion: Conexion, jornada_id: int) -> Fila | None:
    fila = conexion.execute(
        "SELECT documento FROM cafetero.v_exportar_resumen_jornada WHERE id_jornada = %s",
        (jornada_id,),
    ).fetchone()
    return fila["documento"] if fila is not None else None
