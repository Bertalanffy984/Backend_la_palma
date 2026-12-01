from psycopg import ProgrammingError
from psycopg.conninfo import conninfo_to_dict
from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


def parametros_postgres(dsn: SecretStr) -> dict[str, str]:
    try:
        parametros = conninfo_to_dict(dsn.get_secret_value())
    except ProgrammingError:
        raise ValueError("La conexión de PostgreSQL no es válida") from None
    if not parametros.get("user") or not parametros.get("dbname"):
        raise ValueError("La conexión de PostgreSQL debe indicar usuario y base")
    return parametros


class EnvironmentSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


class PostgresSettings(EnvironmentSettings):
    postgres_dsn: SecretStr

    @field_validator("postgres_dsn")
    @classmethod
    def validate_postgres_dsn(cls, dsn: SecretStr) -> SecretStr:
        if parametros_postgres(dsn)["user"] != "servicio_palma":
            raise ValueError("POSTGRES_DSN debe usar el usuario servicio_palma")
        return dsn


class Settings(PostgresSettings):
    jwt_secret: SecretStr
    jwt_expiration_minutes: int = Field(default=30, ge=1, le=1440)

    @field_validator("jwt_secret")
    @classmethod
    def validate_jwt_secret(cls, secret: SecretStr) -> SecretStr:
        if len(secret.get_secret_value().encode()) < 32:
            raise ValueError("JWT_SECRET debe tener al menos 32 bytes")
        return secret


class MongoSettings(EnvironmentSettings):
    mongo_database: str = Field(default="la_palma", min_length=1)
    mongo_collection: str = Field(default="resumenes_jornada", min_length=1)


class WorkerSettings(MongoSettings):
    mongo_uri: SecretStr | None = Field(default=None, min_length=1)
    sync_poll_seconds: float = Field(default=2.0, gt=0)
    sync_lease_seconds: int = Field(default=30, ge=10, le=600)


class SyncSettings(PostgresSettings, WorkerSettings):
    mongo_uri: SecretStr = Field(min_length=1)


class ApiSyncSettings(WorkerSettings):
    sync_in_api: bool = True


class AdminPostgresSettings(EnvironmentSettings):
    postgres_admin_dsn: SecretStr

    @field_validator("postgres_admin_dsn")
    @classmethod
    def validate_admin_dsn(cls, dsn: SecretStr) -> SecretStr:
        parametros_postgres(dsn)
        return dsn


class AdminMongoSettings(MongoSettings):
    mongo_admin_uri: SecretStr = Field(min_length=1)
