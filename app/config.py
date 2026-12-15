
import os
from dataclasses import dataclass, field


def _env(name: str, default: str) -> str:
    return os.getenv(name, default)


def _database_url() -> str:
    url = _env("DATABASE_URL", "sqlite:///./skillconnect.db")
    # Render gives "postgres://..."; SQLAlchemy needs "postgresql+psycopg://..."
    for old in ("postgres://", "postgresql://"):
        if url.startswith(old):
            return "postgresql+psycopg://" + url[len(old):]
    return url


def _csv(value: str) -> list[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


@dataclass(frozen=True)
class Settings:
    app_name: str = "SkillConnect API"
    api_prefix: str = "/api/v1"
    database_url: str = field(default_factory=_database_url)
    secret_key: str = field(default_factory=lambda: _env("SECRET_KEY", "dev-only-secret-change-me-32-characters"))
    algorithm: str = "HS256"
    access_token_expire_minutes: int = field(default_factory=lambda: int(_env("ACCESS_TOKEN_EXPIRE_MINUTES", "120")))
    cors_origins: list[str] = field(default_factory=lambda: _csv(_env("CORS_ORIGINS", "http://localhost:5173")))
    google_client_id: str = field(default_factory=lambda: _env("GOOGLE_CLIENT_ID", ""))  # used by B5
    seed_demo_data: bool = field(default_factory=lambda: _env("SEED_DEMO_DATA", "true").lower() == "true")  # used by B9


settings = Settings()
