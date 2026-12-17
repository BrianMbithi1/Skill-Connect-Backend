# Usage: python scripts/make_admin.py you@example.com
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.database import SessionLocal  # noqa: E402
from app.models import UserRole  # noqa: E402
from app.routers.auth import find_user  # noqa: E402


def make_admin(email: str) -> bool:
    with SessionLocal() as db:
        user = find_user(db, email)
        if user is None:
            print(f"No account found for {email}")
            return False
        user.role = UserRole.admin
        db.commit()
        print(f"{user.email} is now an admin.")
        return True


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python scripts/make_admin.py email@example.com")
    sys.exit(0 if make_admin(sys.argv[1]) else 1)
