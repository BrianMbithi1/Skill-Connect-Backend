from fastapi import APIRouter, HTTPException, status
from sqlalchemy import func, select

from app.deps import DbSession
from app.models import Category, Service
from app.routers.services import visible_services
from app.schemas.catalogue import CategoryOut
from app.schemas.common import Message

router = APIRouter(prefix="/categories", tags=["categories"])


def _with_counts(db: DbSession, categories) -> list[CategoryOut]:
    visible = visible_services().with_only_columns(Service.category_id).subquery()
    counts = dict(db.execute(select(visible.c.category_id, func.count()).group_by(visible.c.category_id)).all())
    result = []
    for category in categories:
        out = CategoryOut.model_validate(category)
        out.service_count = counts.get(category.id, 0)
        result.append(out)
    return result


@router.get("", response_model=list[CategoryOut], summary="List service categories")
def list_categories(db: DbSession):
    return _with_counts(db, db.scalars(select(Category).order_by(Category.id)))


@router.get("/{slug}", response_model=CategoryOut, responses={404: {"model": Message}}, summary="Get one category")
def get_category(slug: str, db: DbSession):
    category = db.scalar(select(Category).where(Category.slug == slug))
    if category is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Category not found")
    return _with_counts(db, [category])[0]
