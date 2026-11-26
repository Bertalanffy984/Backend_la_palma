from app.database.postgres import Conexion, Fila


def listar_veredas(
    conexion: Conexion, municipio_id: int | None, limite: int, offset: int
) -> list[Fila]:
    return conexion.execute(
        """
        SELECT v.id, v.nombre, v.fk_municipio, m.nombre AS municipio
        FROM cafetero.vereda v
        JOIN cafetero.municipio m ON m.id = v.fk_municipio
        WHERE (%(municipio)s::integer IS NULL OR v.fk_municipio = %(municipio)s)
        ORDER BY v.nombre, v.id
        LIMIT %(limite)s OFFSET %(offset)s
        """,
        {"municipio": municipio_id, "limite": limite, "offset": offset},
    ).fetchall()


def obtener_vereda(conexion: Conexion, vereda_id: int) -> Fila | None:
    return conexion.execute(
        """
        SELECT v.id, v.nombre, v.fk_municipio, m.nombre AS municipio
        FROM cafetero.vereda v
        JOIN cafetero.municipio m ON m.id = v.fk_municipio
        WHERE v.id = %s
        """,
        (vereda_id,),
    ).fetchone()


def crear_vereda(conexion: Conexion, nombre: str, municipio_id: int) -> int:
    fila = conexion.execute(
        "INSERT INTO cafetero.vereda (nombre, fk_municipio) VALUES (%s, %s) RETURNING id",
        (nombre, municipio_id),
    ).fetchone()
    if fila is None:
        raise RuntimeError("La nueva vereda no devolvió su identificador")
    return fila["id"]


def actualizar_vereda(
    conexion: Conexion, vereda_id: int, nombre: str | None, municipio_id: int | None
) -> bool:
    cursor = conexion.execute(
        """
        UPDATE cafetero.vereda
        SET nombre = coalesce(%s, nombre), fk_municipio = coalesce(%s, fk_municipio)
        WHERE id = %s
        """,
        (nombre, municipio_id, vereda_id),
    )
    return cursor.rowcount > 0


def eliminar_vereda(conexion: Conexion, vereda_id: int) -> bool:
    cursor = conexion.execute("DELETE FROM cafetero.vereda WHERE id = %s", (vereda_id,))
    return cursor.rowcount > 0
