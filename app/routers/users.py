from fastapi import APIRouter, HTTPException, status

from app.deps import CurrentUser, DbSession
from app.schemas.account import AccountUpdate
from app.schemas.user import UserOut

router = APIRouter(prefix="/users", tags=["users"])


@router.patch("/me", response_model=UserOut, summary="Update my account")
def update_my_account(payload: AccountUpdate, user: CurrentUser, db: DbSession):
    changes = payload.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "No fields provided for update")
    for field, value in changes.items():
        setattr(user, field, value)
    db.commit()
    return UserOut.of(user)
