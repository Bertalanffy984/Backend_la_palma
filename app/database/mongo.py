from typing import Any

from pymongo import MongoClient
from pymongo.collection import Collection
from pymongo.write_concern import WriteConcern

from app.config import MongoSettings

CAMPOS_DECIMALES = ("kg_activos", "kg_por_cobrar", "pagado_cop", "liquidado_pendiente_cop")


def mongo_client(uri: str) -> MongoClient[dict[str, Any]]:
    return MongoClient(uri, tz_aware=True, timeoutMS=5000)


def coleccion_resumenes(
    client: MongoClient[dict[str, Any]], settings: MongoSettings
) -> Collection[dict[str, Any]]:
    return client[settings.mongo_database].get_collection(
        settings.mongo_collection, write_concern=WriteConcern(w="majority")
    )


def esquema_objeto(
    propiedades: dict[str, Any], *, opcionales: tuple[str, ...] = ()
) -> dict[str, Any]:
    return {
        "bsonType": "object",
        "additionalProperties": False,
        "required": [campo for campo in propiedades if campo not in opcionales],
        "properties": propiedades,
    }


def validador_resumenes() -> dict[str, Any]:
    decimales = {campo: {"bsonType": "decimal"} for campo in CAMPOS_DECIMALES}
    entero = {"bsonType": "int"}
    fecha = {"bsonType": "date"}
    metadatos = {"_id": entero, "revision": {"bsonType": "long"}, "sincronizado_en": fecha}
    participante = esquema_objeto(
        {
            "id_participacion": entero,
            "id_trabajador": entero,
            "nombre": {"bsonType": "string"},
            "asistencia": {"enum": ["presente", "inscrito sin pesajes", "ausente"]},
            **decimales,
        }
    )
    resumen = esquema_objeto(
        {
            **metadatos,
            "fecha_inicio": fecha,
            "fecha_fin": {
                "bsonType": ["string", "null"],
                "pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}$",
            },
            "precio_pagar_kg": {"bsonType": "decimal"},
            "participantes": {"bsonType": "array", "items": participante},
            "totales": esquema_objeto({"inscripciones": entero, **decimales}),
        },
        opcionales=("revision",),
    )
    eliminacion = esquema_objeto({**metadatos, "eliminado": {"enum": [True]}})
    return {"$jsonSchema": {"oneOf": [resumen, eliminacion]}}
