from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.database.postgres import Fila
from app.dependencies.auth import requerir_administrador
from app.dependencies.parametros import IdRuta, Limite, Offset, Sesion
from app.models.auth import Cuenta
from app.repositories import usuarios as repositorio
from app.schemas.usuarios import CambiosUsuario, EncargadoDisponible, NuevoUsuario, UsuarioRespuesta
from app.services import usuarios as servicio

router = APIRouter(
    prefix="/admin/usuarios",
    tags=["Administración de usuarios"],
    dependencies=[Depends(requerir_administrador)],
)
Administrador = Annotated[Cuenta, Depends(requerir_administrador)]


@router.get("", response_model=list[UsuarioRespuesta])
def listar_usuarios(conexion: Sesion, limite: Limite = 50, offset: Offset = 0) -> list[Fila]:
    return repositorio.listar_usuarios(conexion, limite, offset)


@router.get("/encargados-disponibles", response_model=list[EncargadoDisponible])
def listar_encargados_disponibles(
    conexion: Sesion, limite: Limite = 50, offset: Offset = 0
) -> list[Fila]:
    return repositorio.listar_encargados_disponibles(conexion, limite, offset)


@router.post("", response_model=UsuarioRespuesta, status_code=status.HTTP_201_CREATED)
def crear_usuario(datos: NuevoUsuario, administrador: Administrador, conexion: Sesion) -> Fila:
    return servicio.crear_usuario(
        conexion,
        administrador.id,
        datos.usuario,
        datos.contrasena.get_secret_value(),
        datos.encargado_id,
        datos.encargado.model_dump() if datos.encargado is not None else {},
    )


@router.get("/{id_cuenta}", response_model=UsuarioRespuesta)
def obtener_usuario(id_cuenta: IdRuta, conexion: Sesion) -> Fila:
    return servicio.obtener_usuario(conexion, id_cuenta)


@router.patch("/{id_cuenta}", response_model=UsuarioRespuesta)
def editar_usuario(
    id_cuenta: IdRuta, datos: CambiosUsuario, administrador: Administrador, conexion: Sesion
) -> Fila:
    return servicio.editar_usuario(
        conexion,
        administrador.id,
        id_cuenta,
        datos.usuario,
        datos.contrasena.get_secret_value() if datos.contrasena is not None else None,
        datos.activo,
    )
