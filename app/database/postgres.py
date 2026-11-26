from typing import Any

from psycopg import Connection
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from app.config import PostgresSettings

Fila = dict[str, Any]
Conexion = Connection[Fila]
PostgresPool = ConnectionPool[Fila]


def postgres_pool(settings: PostgresSettings, *, max_size: int = 8) -> PostgresPool:
    return ConnectionPool(
        conninfo=settings.postgres_dsn.get_secret_value(),
        kwargs={
            "row_factory": dict_row,
            "connect_timeout": 5,
            "options": "-c timezone=America/Bogota -c statement_timeout=15000",
        },
        min_size=0,
        max_size=max_size,
        timeout=5,
        open=False,
    )
