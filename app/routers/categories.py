from fastapi import APIRouter, HTTPException, status
from sqlalchemy import func, select

from app.deps import DbSession
from app.models import Category, Service
from app.routers.services import visible_services
from app.schemas.catalogue import CategoryOut
from app.schemas.common import Message

router = APIRouter(prefix="/categories", tags=["categories"])


def _service_counts(db: DbSession) -> dict[int, int]:
    """{category_id: number of services customers can see} in one query."""
    visible = visible_services().with_only_columns(Service.category_id).subquery()
    rows = db.execute(
        select(visible.c.category_id, func.count()).group_by(visible.c.category_id)
    ).all()
    return dict(rows)


def _out(category: Category, counts: dict[int, int]) -> CategoryOut:
    out = CategoryOut.model_validate(category)
    out.service_count = counts.get(category.id, 0)
    return out


@router.get("", response_model=list[CategoryOut], summary="List service categories")
def list_categories(db: DbSession):
    counts = _service_counts(db)
    return [_out(c, counts) for c in db.scalars(select(Category).order_by(Category.id))]


@router.get(
    "/{slug}",
    response_model=CategoryOut,
    responses={404: {"model": Message}},
    summary="Get one category by its slug",
)
def get_category(slug: str, db: DbSession):
    category = db.scalar(select(Category).where(Category.slug == slug))
    if category is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Category not found")
    return _out(category, _service_counts(db))