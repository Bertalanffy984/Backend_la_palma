from datetime import datetime, timedelta, timezone

from app.models.errores import ErrorOperacion

HORA_BOGOTA = timezone(timedelta(hours=-5))


def hora_local(fecha: datetime) -> datetime:
    if fecha.tzinfo is None:
        return fecha
    try:
        return fecha.astimezone(HORA_BOGOTA).replace(tzinfo=None)
    except OverflowError as exc:
        raise ErrorOperacion("operacion_invalida") from exc
