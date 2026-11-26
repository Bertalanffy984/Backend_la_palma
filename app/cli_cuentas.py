from argparse import ArgumentParser
from getpass import GetPassWarning, getpass
from warnings import catch_warnings, simplefilter

import psycopg
from psycopg.errors import ForeignKeyViolation, UniqueViolation
from pydantic import ValidationError

from app.config import AdminPostgresSettings
from app.models.auth import Rol
from app.repositories.auth import insertar_cuenta
from app.schemas.auth import validar_usuario
from app.security import LONGITUD_MAXIMA_CONTRASENA, generar_hash


def main() -> None:
    parser = ArgumentParser(description="Crear una cuenta personal de La Palma")
    parser.add_argument("usuario")
    parser.add_argument("--rol", type=Rol, choices=list(Rol), required=True)
    parser.add_argument("--encargado-id", type=int)
    args = parser.parse_args()

    try:
        usuario = validar_usuario.validate_python(args.usuario)
    except ValidationError:
        parser.error("El nombre de usuario debe tener de 1 a 80 caracteres.")

    if args.rol == Rol.ENCARGADO:
        if args.encargado_id is None or not 1 <= args.encargado_id <= 2_147_483_647:
            parser.error("Indica un identificador de encargado válido con --encargado-id.")
    elif args.encargado_id is not None:
        parser.error("La cuenta de administrador se crea sin --encargado-id.")

    try:
        config = AdminPostgresSettings()
    except ValidationError:
        parser.error("Configura POSTGRES_ADMIN_DSN en .env o en el entorno.")

    try:
        with catch_warnings():
            simplefilter("error", GetPassWarning)
            contrasena = getpass("Contraseña: ")
            confirmacion = getpass("Repite la contraseña: ")
    except (EOFError, GetPassWarning, KeyboardInterrupt):
        parser.error("Usa una terminal interactiva para ingresar la contraseña de forma privada.")

    if not 1 <= len(contrasena) <= LONGITUD_MAXIMA_CONTRASENA:
        parser.error(f"La contraseña debe tener de 1 a {LONGITUD_MAXIMA_CONTRASENA} caracteres.")
    if contrasena != confirmacion:
        parser.error("Las contraseñas deben coincidir.")

    contrasena_hash = generar_hash(contrasena)
    try:
        with psycopg.connect(
            config.postgres_admin_dsn.get_secret_value(), connect_timeout=5
        ) as conexion:
            insertar_cuenta(conexion, usuario, contrasena_hash, args.rol, args.encargado_id)
    except UniqueViolation:
        parser.error("El usuario o el encargado ya tiene una cuenta.")
    except ForeignKeyViolation:
        parser.error("El encargado indicado no existe.")
    except psycopg.Error:
        parser.error(
            "No se pudo crear la cuenta. Comprueba la conexión y el esquema de PostgreSQL."
        )

    print(f"Cuenta '{usuario}' creada con rol {args.rol.value}.")


if __name__ == "__main__":
    main()
