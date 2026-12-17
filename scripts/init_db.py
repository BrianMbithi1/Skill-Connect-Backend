# Creates the tables and adds the starting data. The deploy workflow runs this before going live.
# To run it yourself: DATABASE_URL="<Supabase link>" python scripts/init_db.py
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.database import Base, SessionLocal, engine  # noqa: E402
from app.seed import run_seed  # noqa: E402


def init_db(bind=engine, session_factory=SessionLocal) -> None:
    Base.metadata.create_all(bind=bind)
    with session_factory() as db:
        run_seed(db)


if __name__ == "__main__":
    init_db()
    print("Database ready")
