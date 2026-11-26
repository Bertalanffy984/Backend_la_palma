from sys import stderr
from typing import Any

from pydantic import ValidationError
from pymongo.database import Database
from pymongo.errors import CollectionInvalid, PyMongoError

from app.config import AdminMongoSettings
from app.database.mongo import mongo_client, validador_resumenes


def instalar_validador(database: Database[dict[str, Any]], nombre: str) -> None:
    opciones = {
        "validator": validador_resumenes(),
        "validationLevel": "strict",
        "validationAction": "error",
    }
    try:
        database.create_collection(nombre, **opciones)
    except CollectionInvalid:
        database.command("collMod", nombre, **opciones)


def main() -> int:
    try:
        settings = AdminMongoSettings()
    except ValidationError:
        print("Configura MONGO_ADMIN_URI en .env o en el entorno.", file=stderr)
        return 2
    try:
        with mongo_client(settings.mongo_admin_uri.get_secret_value()) as mongo:
            instalar_validador(mongo[settings.mongo_database], settings.mongo_collection)
    except PyMongoError as exc:
        print(f"No se pudo instalar el validador de MongoDB ({type(exc).__name__}).", file=stderr)
        return 1
    print(f"Validador instalado en {settings.mongo_database}.{settings.mongo_collection}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
