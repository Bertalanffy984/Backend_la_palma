import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exception_handlers import http_exception_handler
from fastapi.exceptions import RequestValidationError
from psycopg import Error
from pydantic import ValidationError

from app.config import ApiSyncSettings, Settings
from app.database.postgres import postgres_pool
from app.models.errores import ErrorOperacion
from app.routers import (
    auditoria,
    auth,
    compradoras,
    jornadas,
    municipios,
    pagos,
    precios,
    recoleccion,
    reportes_jornadas,
    reportes_ventas,
    sincronizacion,
    trabajadores,
    usuarios,
    ventas,
    veredas,
)
from app.utils.errores_http import error_http, responder_error_operacion
from app.worker import sincronizacion_en_api

logger = logging.getLogger(__name__)


def create_app(
    settings: Settings | None = None, *, sync_settings: ApiSyncSettings | None = None
) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        try:
            app.state.settings = settings or Settings()
        except ValidationError:
            raise RuntimeError("Configura POSTGRES_DSN y JWT_SECRET en .env.") from None
        configuracion_sync = sync_settings
        if settings is None and configuracion_sync is None:
            try:
                configuracion_sync = ApiSyncSettings()
            except ValidationError:
                logger.error("La configuración de sincronización en .env no es válida")
        with postgres_pool(app.state.settings) as pool:
            app.state.postgres = pool
            async with sincronizacion_en_api(pool, configuracion_sync):
                yield

    app = FastAPI(title="La Palma", lifespan=lifespan)
    app.include_router(auth.router)
    app.include_router(auditoria.router)
    app.include_router(usuarios.router)
    app.include_router(jornadas.router)
    app.include_router(recoleccion.router)
    app.include_router(pagos.router)
    app.include_router(reportes_jornadas.router)
    app.include_router(municipios.router)
    app.include_router(veredas.router)
    app.include_router(trabajadores.router)
    app.include_router(compradoras.router)
    app.include_router(precios.router)
    app.include_router(ventas.router)
    app.include_router(reportes_ventas.router)
    app.include_router(sincronizacion.router)
    app.add_exception_handler(ErrorOperacion, responder_error_operacion)

    @app.exception_handler(RequestValidationError)
    async def datos_invalidos(request: Request, exc: RequestValidationError):
        error = error_http("entrada_invalida")
        error.detail["campos"] = [
            {"ubicacion": campo["loc"], "tipo": campo["type"]} for campo in exc.errors()
        ]
        return await http_exception_handler(request, error)

    @app.exception_handler(Error)
    async def error_postgres(request: Request, exc: Error):
        logger.error("Error de PostgreSQL (%s)", exc.sqlstate or type(exc).__name__)
        return await http_exception_handler(request, error_http("error_interno"))

    @app.get("/salud", tags=["salud"])
    def salud() -> dict[str, str]:
        return {"estado": "activo"}

    return app


app = create_app()
