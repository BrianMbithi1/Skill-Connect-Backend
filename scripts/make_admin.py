import sys

from sqlalchemy import func, select

from app.database import SessionLocal
from app.models import User, UserRole


def make_admin(email: str):
    with SessionLocal() as db:
        user = db.scalar(
            select(User).where(func.lower(User.email) == email.lower())
        )

        if user is None:
            print(f"No account found for {email}")
            return False

        user.role = UserRole.admin
        db.commit()

        print(f"{user.email} is now an admin.")
        return True


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python scripts/make_admin.py email@example.com")
        sys.exit(1)

    success = make_admin(sys.argv[1])
    sys.exit(0 if success else 1)