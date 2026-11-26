from typing import Any

from psycopg import Connection

from app.models.auth import Cuenta, Rol


def _cuenta(fila: dict[str, Any]) -> Cuenta:
    return Cuenta(
        id=fila["id"],
        usuario=fila["usuario"],
        rol=Rol(fila["rol"]),
        fk_encargado=fila["fk_encargado"],
        activo=fila["activo"],
        version_sesion=fila["version_sesion"],
    )


def buscar_credenciales(
    conexion: Connection[dict[str, Any]], usuario: str
) -> tuple[Cuenta, str] | None:
    fila = conexion.execute(
        """
        SELECT id, usuario, rol, fk_encargado, activo, version_sesion, contrasena_hash
        FROM cafetero.cuenta_aplicacion
        WHERE usuario = %s
        """,
        (usuario,),
    ).fetchone()
    if fila is None:
        return None
    return _cuenta(fila), fila["contrasena_hash"]


def buscar_cuenta(conexion: Connection[dict[str, Any]], id_cuenta: int) -> Cuenta | None:
    fila = conexion.execute(
        """
        SELECT id, usuario, rol, fk_encargado, activo, version_sesion
        FROM cafetero.cuenta_aplicacion
        WHERE id = %s
        """,
        (id_cuenta,),
    ).fetchone()
    return _cuenta(fila) if fila is not None else None


def insertar_cuenta(
    conexion: Connection,
    usuario: str,
    contrasena_hash: str,
    rol: Rol,
    fk_encargado: int | None,
) -> None:
    conexion.execute(
        """
        INSERT INTO cafetero.cuenta_aplicacion (usuario, contrasena_hash, rol, fk_encargado)
        VALUES (%s, %s, %s, %s)
        """,
        (usuario, contrasena_hash, rol.value, fk_encargado),
    )
