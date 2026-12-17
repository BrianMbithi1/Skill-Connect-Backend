import os
from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker
from sqlalchemy.pool import NullPool

from app.config import settings


def engine_options(url: str, on_vercel: bool) -> dict:
    if url.startswith("sqlite"):
        return {"connect_args": {"check_same_thread": False}}
    # Supabase's pooler doesn't support prepared statements, so we switch them off.
    options = {"connect_args": {"prepare_threshold": None}}
    if on_vercel:
        # Each Vercel request is short-lived, so open a fresh connection every time.
        options["poolclass"] = NullPool
    else:
        options["pool_pre_ping"] = True
    return options


engine = create_engine(settings.database_url, **engine_options(settings.database_url, bool(os.getenv("VERCEL"))))
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


def get_db() -> Iterator[Session]:
    with SessionLocal() as db:
        yield db
