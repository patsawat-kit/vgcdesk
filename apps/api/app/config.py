from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "local"
    log_level: str = "info"
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_cors_origins: str = "http://localhost:3000"
    database_url: str = "postgresql+psycopg://vgcdesk:vgcdesk@postgres:5432/vgcdesk"
    migration_database_url: str = (
        "postgresql+psycopg://vgcdesk:vgcdesk@localhost:5432/vgcdesk"
    )

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
