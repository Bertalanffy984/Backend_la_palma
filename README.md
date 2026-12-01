# Backend de La Palma

PostgreSQL registra las operaciones de finca. El proceso de sincronización lee `cafetero.v_exportar_resumen_jornada` y mantiene un documento por jornada en MongoDB. Cada encargado usa su propia cuenta de aplicación. La cuenta de aplicación `admin_palma` consulta el historial de pesajes con su propio inicio de sesión.

## Preparación local

Requiere Python 3.12 o superior, `uv`, una base PostgreSQL preparada con `la_palma_1.sql` y una instancia de MongoDB. Instala las dependencias desde la raíz del proyecto y copia la plantilla si todavía falta el archivo local.

```powershell
uv sync --locked
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

El proyecto usa un único `.env`. Completa `POSTGRES_DSN` con el usuario `servicio_palma`, `MONGO_URI` con la conexión del usuario de servicio de MongoDB y `JWT_SECRET` con la clave de firma de la API. En la colección configurada, el proceso necesita permiso para leer, actualizar e insertar documentos.

`la_palma_1.sql` contiene el esquema, los permisos, las cuentas de aplicación, la auditoría y la sincronización de PostgreSQL. En una instalación nueva, ejecuta `CREATE DATABASE la_palma` por separado desde una conexión a `postgres` con autocommit. Abre una conexión a `la_palma` para ejecutar el resto del script con los permisos técnicos correspondientes. En una base existente, aplica únicamente los bloques incorporados que falten.

Para preparar el validador de MongoDB, completa `MONGO_ADMIN_URI` en `.env` o en el entorno de la terminal. Detén el proceso de sincronización antes de actualizar una colección existente.

```powershell
uv run python -m app.cli_mongo
```

El validador admite los resúmenes anteriores sin `revision` y las marcas de eliminación.

Para crear la primera cuenta administradora, configura `POSTGRES_ADMIN_DSN` con el rol de PostgreSQL `admin_palma` en `.env` o en la terminal. El comando pide la contraseña para `/auth/login`, que se configura por separado de la contraseña de PostgreSQL.

```powershell
uv run python -m app.cli_cuentas admin_palma --rol administrador
```

Arranca la API desde la raíz del proyecto:

```powershell
uv run fastapi dev --reload
```

La API procesa la cola de resúmenes en segundo plano cuando `MONGO_URI` está configurada. Para ejecutar el proceso por separado, configura `SYNC_IN_API=false` en `.env` y arráncalo en otra terminal.

```powershell
uv run python -m app.worker
```

Los contratos de la API están en `/docs`. Inicia sesión en `POST /auth/login` con `usuario` y `contrasena`. Usa el `access_token` con `Authorization: Bearer <token>` en las rutas protegidas.

| Ruta | Acceso |
|---|---|
| `GET /auth/me` | Cuenta autenticada |
| `GET /auditoria/pesajes` | Administrador de la aplicación |
| `/admin/usuarios` | Administración de cuentas de encargados |
| `/trabajadores` | Gestión de trabajadores |
| `/municipios`, `/veredas` | Registro, consulta, edición y eliminación de ubicaciones |
| `/jornadas`, `/participaciones`, `/pagos` | Jornadas, recolección y pagos |
| `PATCH /jornadas/{id}/cierre` | Cerrar una jornada con `fecha_fin` en formato `AAAA-MM-DD` |
| `POST /participaciones/{id}/pesajes/{fecha_hora_pesaje}/reactivar` | Restaurar un pesaje inactivo de una jornada abierta |
| `/compradoras`, `/precios` | Compradoras y tarifas históricas por fecha |
| `/ventas`, `/reportes/ventas` | Registro, consulta y reporte de ventas |
| `GET /jornadas/{id}/sincronizacion` | Cuenta autenticada |

Las rutas operativas y los reportes se reservan a cuentas de encargados. Con la jornada abierta se pueden inscribir trabajadores y registrar, corregir, inactivar o reactivar pesajes. Después del cierre se pueden liquidar los kilos que sigan por liquidar y confirmar pagos pendientes. Repetir el cierre con la misma fecha devuelve la jornada existente y conserva su revisión de sincronización.

Los encargados gestionan municipios y veredas con `GET`, `POST`, `PATCH` y `DELETE`. PostgreSQL protege las relaciones existentes. La API devuelve `409` al intentar borrar un municipio con veredas o una vereda con trabajadores.

Al registrar una venta, la API toma el encargado de la sesión y obtiene la compradora de `fk_precio`. PostgreSQL calcula el precio por kilo, las cargas y el importe. Para una tarifa nueva, crea otro registro en `/precios` y conserva los registros que ya se usaron en ventas. El reporte `/reportes/ventas` permite filtrar por jornada, compradora y tipo de café.

## Alta de encargados desde la administración

Inicia sesión como `admin_palma` y usa el token obtenido en `POST /admin/usuarios`. En una base sin encargados puedes crear el perfil y la cuenta en la misma petición.

```json
{
  "usuario": "encargado1",
  "contrasena": "<clave de la cuenta>",
  "encargado": {
    "nombre_1": "Ana",
    "apellido_1": "Rojas"
  }
}
```

Si la persona ya existe, consulta `GET /admin/usuarios/encargados-disponibles` y envía su `encargado_id` en el alta. Con `PATCH /admin/usuarios/{id_cuenta}` puedes cambiar el usuario o la contraseña, y desactivar o reactivar el acceso mediante `activo`. Cambiar la contraseña o el estado invalida los JWT anteriores de esa cuenta.

## Sincronización

Cada cambio relevante registra una revisión pendiente en la misma transacción de PostgreSQL. El proceso confirma la revisión después de guardarla en MongoDB y reintenta los fallos con espera progresiva. Una revisión anterior se descarta al intentar actualizar una revisión más reciente. La aplicación puede consultar si la jornada está al día mediante su endpoint de sincronización.

Cuando un reintento encuentra un documento ya publicado, el proceso compara el resumen y su revisión antes de confirmarlo. Si difieren y la tarea sigue vigente, queda pendiente con `ultimo_error` igual a `RevisionMongoIncompatible`.

Para procesar una sola jornada pendiente, ejecuta `uv run python -m app.worker --jornada 2`. En MongoDB, los documentos con `eliminado: true` son marcas de eliminación que conservan la revisión. Para consultar resúmenes vigentes directamente en MongoDB, usa el filtro `{ eliminado: { $ne: true } }`.

## Producción

Prepara PostgreSQL con `la_palma_1.sql` y el validador de MongoDB con las credenciales técnicas antes de arrancar los procesos. El `.env` de ejecución solo necesita los valores de servicio. En un entorno de producción puedes instalar las dependencias de ejecución sin las herramientas de desarrollo.

```powershell
uv sync --locked --no-dev
uv run --locked --no-dev uvicorn app.main:app
```

Si configuraste `SYNC_IN_API=false`, arranca el proceso de sincronización con `uv run --locked --no-dev python -m app.worker`.

## Pruebas

Las pruebas y la colección de Insomnia se conservan localmente en `tests/`, que se ignora en Git. Si tienes esa carpeta, puedes ejecutar las pruebas con los siguientes comandos.

```powershell
uv run pytest -m 'not integration'
uv run ruff check .
```

La suite de integración usa copias aisladas de las bases. Carga `la_palma_1.sql` con sus datos de prueba en PostgreSQL y configura `TEST_POSTGRES_ADMIN_DSN`, `TEST_POSTGRES_DSN` y `TEST_MONGO_URI` para las instancias aisladas. Las pruebas crean datos temporales en PostgreSQL y bases temporales en MongoDB.

```powershell
uv run pytest -m integration
```
