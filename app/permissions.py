
from typing import Annotated

from fastapi import Depends, HTTPException, status

from app.deps import CurrentUser
from app.models import User, UserRole


def require_roles(*allowed_roles: UserRole):
    def role_checker(current_user: CurrentUser) -> User:
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to access this resource.",
            )

        return current_user

    return role_checker


# Shortcuts used by the other issues (B8 admin, B9 services, B10 bookings, B11 reviews):
#   def add_service(user: ProviderUser): ...   → 403 for anyone who isn't a provider
CustomerUser = Annotated[User, Depends(require_roles(UserRole.customer))]
ProviderUser = Annotated[User, Depends(require_roles(UserRole.provider))]
AdminUser = Annotated[User, Depends(require_roles(UserRole.admin))]
