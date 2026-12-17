import os


def _database_url() -> str:
    url = os.getenv("DATABASE_URL", "sqlite:///./skillconnect.db")
    # Supabase gives a postgresql:// link, but SQLAlchemy needs to be told to use psycopg.
    for prefix in ("postgres://", "postgresql://"):
        if url.startswith(prefix):
            return "postgresql+psycopg://" + url[len(prefix):]
    return url


class Settings:
    app_name = "SkillConnect API"
    api_prefix = "/api/v1"
    algorithm = "HS256"

    def __init__(self):
        self.database_url = _database_url()
        self.secret_key = os.getenv("SECRET_KEY", "dev-only-secret-change-me-32-characters")
        self.access_token_expire_minutes = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "120"))
        origins = os.getenv("CORS_ORIGINS", "http://localhost:5173")
        self.cors_origins = [o.strip() for o in origins.split(",") if o.strip()]
        self.google_client_id = os.getenv("GOOGLE_CLIENT_ID", "")
        self.seed_demo_data = os.getenv("SEED_DEMO_DATA", "true").lower() == "true"


settings = Settings()
