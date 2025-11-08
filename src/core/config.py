from dotenv import load_dotenv
from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

load_dotenv()


class AppConfig(BaseSettings):
    debug: bool = Field(description="Swagger show", default=False)

    model_config = SettingsConfigDict(env_file_encoding="utf-8")


class PostgresConfig(BaseSettings):
    user: str = Field(
        default="postgres",
    )
    password: SecretStr = Field(description="<PASSWORD>")
    host: str = Field(default="0.0.0.0")
    port: int = Field(default=5432)
    name: str = Field(default="incident_db")

    @property
    def dsn(self):
        return (
            f"postgresql+asyncpg://{self.user}:"
            + f"{self.password.get_secret_value()}@{self.host}:"
            + f"{self.port}/{self.name}"
        )

    model_config = SettingsConfigDict(env_prefix="POSTGRES_", env_file_encoding="utf-8")


class Config(BaseSettings):
    app: AppConfig = AppConfig()
    db: PostgresConfig = PostgresConfig()


config = Config()
