
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, status
from sqlalchemy import func, select

from app.deps import DbSession, get_or_404
from app.models import Booking, BookingStatus, ProviderProfile, Review
from app.permissions import CustomerUser
from app.schemas.common import Message
from app.schemas.review import ReviewCreate, ReviewOut

router = APIRouter(tags=["reviews"])


def _out(review: Review) -> ReviewOut:
    return ReviewOut(
        id=review.id, rating=review.rating, comment=review.comment, created_at=review.created_at,
        customer_name=review.customer.full_name, service_name=review.booking.service.name,
    )


def _update_rating(db: DbSession, provider_id: int) -> None:
    avg, count = db.execute(
        select(func.avg(Review.rating), func.count(Review.id)).where(Review.provider_id == provider_id)
    ).one()
    provider = db.get(ProviderProfile, provider_id)
    provider.rating_avg = round(float(avg or 0), 1)
    provider.rating_count = count


@router.post(
    "/bookings/{booking_id}/review",
    response_model=ReviewOut,
    status_code=status.HTTP_201_CREATED,
    responses={400: {"model": Message}, 404: {"model": Message}, 409: {"model": Message}},
    summary="Review a completed booking",
)
def create_review(booking_id: int, payload: ReviewCreate, user: CustomerUser, db: DbSession):
    booking = db.get(Booking, booking_id)
    if booking is None or booking.customer_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Booking not found")
    if booking.status != BookingStatus.completed:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "You can review a job once it's completed")
    if booking.review is not None:
        raise HTTPException(status.HTTP_409_CONFLICT, "You've already reviewed this job")
    review = Review(booking=booking, customer_id=user.id, provider_id=booking.provider_id, **payload.model_dump())
    db.add(review)
    db.flush()  # make the new review count in the average below
    _update_rating(db, booking.provider_id)
    db.commit()
    return _out(review)


@router.get("/providers/{provider_id}/reviews", response_model=list[ReviewOut], summary="A provider's reviews")
def list_reviews(provider_id: int, db: DbSession, limit: Annotated[int, Query(ge=1, le=50)] = 20):
    get_or_404(db, ProviderProfile, provider_id)
    stmt = (
        select(Review).where(Review.provider_id == provider_id)
        .order_by(Review.created_at.desc(), Review.id.desc()).limit(limit)
    )
    return [_out(r) for r in db.scalars(stmt)]
