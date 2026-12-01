from dataclasses import dataclass

from fastapi import HTTPException, Request, Response, status
from fastapi.exception_handlers import http_exception_handler

from app.models.errores import ErrorOperacion


@dataclass(frozen=True, slots=True)
class ErrorHTTP:
    estado: int
    mensaje: str


_ERRORES = {
    "credenciales_invalidas": ErrorHTTP(status.HTTP_401_UNAUTHORIZED, "Credenciales inválidas."),
    "token_invalido": ErrorHTTP(status.HTTP_401_UNAUTHORIZED, "Sesión inválida o vencida."),
    "acceso_denegado": ErrorHTTP(
        status.HTTP_403_FORBIDDEN, "No tienes permiso para esta operación."
    ),
    "usuario_duplicado": ErrorHTTP(status.HTTP_409_CONFLICT, "Ya existe ese nombre de usuario."),
    "encargado_ya_asociado": ErrorHTTP(
        status.HTTP_409_CONFLICT, "El encargado ya tiene una cuenta asociada."
    ),
    "recurso_no_encontrado": ErrorHTTP(status.HTTP_404_NOT_FOUND, "No se encontró el recurso."),
    "pesaje_duplicado": ErrorHTTP(status.HTTP_409_CONFLICT, "Ya existe un pesaje a esa hora."),
    "pesaje_no_modificable": ErrorHTTP(
        status.HTTP_409_CONFLICT, "El pesaje no se puede modificar."
    ),
    "participacion_duplicada": ErrorHTTP(
        status.HTTP_409_CONFLICT, "El trabajador ya está inscrito."
    ),
    "jornada_ya_cerrada": ErrorHTTP(
        status.HTTP_409_CONFLICT, "La jornada ya tiene una fecha de cierre."
    ),
    "recoleccion_jornada_cerrada": ErrorHTTP(
        status.HTTP_409_CONFLICT, "La jornada está cerrada y su recolección ya no se puede modificar."
    ),
    "cierre_antes_del_inicio": ErrorHTTP(
        status.HTTP_422_UNPROCESSABLE_CONTENT,
        "La fecha de cierre debe ser igual o posterior al inicio.",
    ),
    "documento_trabajador_duplicado": ErrorHTTP(
        status.HTTP_409_CONFLICT, "Ya existe un trabajador con ese documento."
    ),
    "telefono_trabajador_duplicado": ErrorHTTP(
        status.HTTP_409_CONFLICT, "Ya existe un trabajador con ese teléfono."
    ),
    "trabajador_en_uso": ErrorHTTP(
        status.HTTP_409_CONFLICT, "El trabajador tiene participaciones registradas."
    ),
    "vereda_no_encontrada": ErrorHTTP(status.HTTP_404_NOT_FOUND, "No se encontró la vereda."),
    "telefono_duplicado": ErrorHTTP(status.HTTP_409_CONFLICT, "El teléfono ya está registrado."),
    "recurso_en_uso": ErrorHTTP(
        status.HTTP_409_CONFLICT, "Hay registros asociados a este recurso."
    ),
    "entrada_invalida": ErrorHTTP(
        status.HTTP_422_UNPROCESSABLE_CONTENT, "Revisa los datos enviados."
    ),
    "operacion_invalida": ErrorHTTP(
        status.HTTP_422_UNPROCESSABLE_CONTENT, "La operación no es válida con los datos actuales."
    ),
    "error_interno": ErrorHTTP(
        status.HTTP_500_INTERNAL_SERVER_ERROR, "Error interno del servidor."
    ),
    "base_no_disponible": ErrorHTTP(
        status.HTTP_503_SERVICE_UNAVAILABLE, "La base de datos no está disponible."
    ),
}


def error_http(clave: str, *, headers: dict[str, str] | None = None) -> HTTPException:
    if clave not in _ERRORES:
        clave = "error_interno"
    error = _ERRORES[clave]
    if error.estado == status.HTTP_401_UNAUTHORIZED:
        headers = {"WWW-Authenticate": "Bearer", **(headers or {})}
    return HTTPException(
        status_code=error.estado,
        detail={"codigo": clave, "mensaje": error.mensaje},
        headers=headers,
    )


async def responder_error_operacion(request: Request, exc: ErrorOperacion) -> Response:
    return await http_exception_handler(request, error_http(exc.clave))
