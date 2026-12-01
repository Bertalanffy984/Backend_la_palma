from app.database.postgres import Conexion, Fila

PERFILES_ENCARGADOS = """
    SELECT id, concat_ws(' ', nombre_1, NULLIF(nombre_2, ''), apellido_1, NULLIF(apellido_2, ''))
               AS nombre_encargado
    FROM (
        SELECT fk_encargado AS id, nombre_1, nombre_2, apellido_1, apellido_2
        FROM cafetero.v_usuarios_encargados
        UNION
        SELECT id, nombre_1, nombre_2, apellido_1, apellido_2
        FROM cafetero.v_encargados_disponibles
    ) AS perfiles
"""


def listar_usuarios(conexion: Conexion, limite: int, offset: int) -> list[Fila]:
    return conexion.execute(
        """
        SELECT id, usuario, activo, fk_encargado, nombre_1, nombre_2, apellido_1, apellido_2,
               telefono
        FROM cafetero.v_usuarios_encargados
        ORDER BY usuario, id
        LIMIT %s OFFSET %s
        """,
        (limite, offset),
    ).fetchall()


def listar_encargados_disponibles(conexion: Conexion, limite: int, offset: int) -> list[Fila]:
    return conexion.execute(
        """
        SELECT id, nombre_1, nombre_2, apellido_1, apellido_2, telefono
        FROM cafetero.v_encargados_disponibles
        ORDER BY apellido_1, nombre_1, id
        LIMIT %s OFFSET %s
        """,
        (limite, offset),
    ).fetchall()


def obtener_usuario(conexion: Conexion, id_cuenta: int) -> Fila | None:
    return conexion.execute(
        """
        SELECT id, usuario, activo, fk_encargado, nombre_1, nombre_2, apellido_1, apellido_2,
               telefono
        FROM cafetero.v_usuarios_encargados
        WHERE id = %s
        """,
        (id_cuenta,),
    ).fetchone()


def crear_usuario(
    conexion: Conexion,
    admin_id: int,
    usuario: str,
    contrasena_hash: str,
    encargado_id: int | None,
    *,
    nombre_1: str | None = None,
    nombre_2: str | None = None,
    apellido_1: str | None = None,
    apellido_2: str | None = None,
    telefono: str | None = None,
) -> int:
    fila = conexion.execute(
        "SELECT cafetero.crear_usuario_encargado(%s, %s, %s, %s, %s, %s, %s, %s, %s) AS id",
        (
            admin_id,
            usuario,
            contrasena_hash,
            encargado_id,
            nombre_1,
            nombre_2,
            apellido_1,
            apellido_2,
            telefono,
        ),
    ).fetchone()
    if fila is None or fila["id"] is None:
        raise RuntimeError("La cuenta creada no devolvió su identificador.")
    return fila["id"]


def editar_usuario(
    conexion: Conexion,
    admin_id: int,
    id_cuenta: int,
    usuario: str | None,
    contrasena_hash: str | None,
    activo: bool | None,
) -> bool:
    fila = conexion.execute(
        "SELECT cafetero.editar_usuario_encargado(%s, %s, %s, %s, %s) AS id",
        (admin_id, id_cuenta, usuario, contrasena_hash, activo),
    ).fetchone()
    return fila is not None and fila["id"] is not None
