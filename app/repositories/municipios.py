from app.database.postgres import Conexion, Fila


def listar_municipios(conexion: Conexion, limite: int, offset: int) -> list[Fila]:
    return conexion.execute(
        "SELECT id, nombre FROM cafetero.municipio ORDER BY nombre, id LIMIT %s OFFSET %s",
        (limite, offset),
    ).fetchall()


def obtener_municipio(conexion: Conexion, municipio_id: int) -> Fila | None:
    return conexion.execute(
        "SELECT id, nombre FROM cafetero.municipio WHERE id = %s", (municipio_id,)
    ).fetchone()


def crear_municipio(conexion: Conexion, nombre: str) -> Fila:
    fila = conexion.execute(
        "INSERT INTO cafetero.municipio (nombre) VALUES (%s) RETURNING id, nombre", (nombre,)
    ).fetchone()
    if fila is None:
        raise RuntimeError("El municipio insertado no devolvió un registro")
    return fila


def actualizar_municipio(conexion: Conexion, municipio_id: int, nombre: str) -> Fila | None:
    return conexion.execute(
        "UPDATE cafetero.municipio SET nombre = %s WHERE id = %s RETURNING id, nombre",
        (nombre, municipio_id),
    ).fetchone()


def eliminar_municipio(conexion: Conexion, municipio_id: int) -> bool:
    return (
        conexion.execute(
            "DELETE FROM cafetero.municipio WHERE id = %s RETURNING id", (municipio_id,)
        ).fetchone()
        is not None
    )
