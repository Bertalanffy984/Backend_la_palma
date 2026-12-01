from app.database.postgres import Conexion, Fila


def obtener_resumen(conexion: Conexion, jornada_id: int) -> Fila | None:
    fila = conexion.execute(
        """
        SELECT documento, cafetero.jornada_por_liquidar(id_jornada) AS puede_liquidar
        FROM cafetero.v_exportar_resumen_jornada
        WHERE id_jornada = %s
        """,
        (jornada_id,),
    ).fetchone()
    return {**fila["documento"], "puede_liquidar": fila["puede_liquidar"]} if fila else None
