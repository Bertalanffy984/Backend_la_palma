from collections.abc import Iterator
from typing import Any

from fastapi import Request
from psycopg import Connection, OperationalError
from psycopg_pool import PoolTimeout

from app.config import Settings
from app.utils.errores_http import error_http


def get_settings(request: Request) -> Settings:
    return request.app.state.settings


def get_postgres(request: Request) -> Iterator[Connection[dict[str, Any]]]:
    try:
        with request.app.state.postgres.connection() as connection:
            yield connection
    except (PoolTimeout, OperationalError) as exc:
        raise error_http("base_no_disponible") from exc
