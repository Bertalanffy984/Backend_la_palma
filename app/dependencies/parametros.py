from typing import Annotated

from fastapi import Depends, Path, Query

from app.database.postgres import Conexion
from app.dependencies.database import get_postgres

Sesion = Annotated[Conexion, Depends(get_postgres, scope="function")]
IdRuta = Annotated[int, Path(gt=0, le=2_147_483_647)]
Limite = Annotated[int, Query(ge=1, le=100)]
Offset = Annotated[int, Query(ge=0, le=2_147_483_647)]
