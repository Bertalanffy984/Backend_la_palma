from datetime import UTC, datetime, timedelta
from secrets import token_urlsafe

import jwt
from pwdlib import PasswordHash
from pwdlib.exceptions import PwdlibError

_ALGORITMO = "HS256"
_EMISOR = "la-palma"
_HASH_CONTRASENA = PasswordHash.recommended()
_HASH_SIMULADO = _HASH_CONTRASENA.hash(token_urlsafe())
LONGITUD_MAXIMA_CONTRASENA = 1024


def generar_hash(contrasena: str) -> str:
    return _HASH_CONTRASENA.hash(contrasena)


def verificar_contrasena(contrasena: str, contrasena_hash: str | None) -> bool:
    if not 1 <= len(contrasena) <= LONGITUD_MAXIMA_CONTRASENA:
        return False
    try:
        verificada = _HASH_CONTRASENA.verify(contrasena, contrasena_hash or _HASH_SIMULADO)
    except PwdlibError:
        _HASH_CONTRASENA.verify(contrasena, _HASH_SIMULADO)
        return False
    return contrasena_hash is not None and verificada


def emitir_token(id_cuenta: int, secreto: str, minutos: int, *, version_sesion: int = 0) -> str:
    ahora = datetime.now(UTC)
    return jwt.encode(
        {
            "sub": str(id_cuenta),
            "iss": _EMISOR,
            "iat": ahora,
            "exp": ahora + timedelta(minutes=minutos),
            "version_sesion": version_sesion,
        },
        secreto,
        algorithm=_ALGORITMO,
    )


def leer_token(token: str, secreto: str) -> tuple[int, int]:
    contenido = jwt.decode(
        token,
        secreto,
        algorithms=[_ALGORITMO],
        issuer=_EMISOR,
        options={"require": ["sub", "iss", "iat", "exp"]},
    )
    sujeto = contenido["sub"]
    if not isinstance(sujeto, str) or not (
        1 <= len(sujeto) <= 10 and sujeto.isascii() and sujeto.isdecimal()
    ):
        raise jwt.InvalidSubjectError("Identificador de cuenta inválido")
    id_cuenta = int(sujeto)
    if not 1 <= id_cuenta <= 2_147_483_647:
        raise jwt.InvalidSubjectError("Identificador de cuenta inválido")
    version_sesion = contenido.get("version_sesion", 0)
    if type(version_sesion) is not int or not 0 <= version_sesion <= 9_223_372_036_854_775_807:
        raise jwt.InvalidTokenError("Versión de sesión inválida")
    return id_cuenta, version_sesion
