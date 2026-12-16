from typing import Literal

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.booking_flow import ACTIVE, Actor, check_move, next_steps
from app.deps import CurrentUser, DbSession
from app.models import Booking, Service, Urgency, User
from app.permissions import CustomerUser, ProviderUser
from app.routers.services import visible_services
from app.schemas.booking import Availability, BookingCreate, BookingOut, StatusChange
from app.schemas.common import Message

router = APIRouter(tags=["bookings"])


def _actor(booking: Booking, user: User) -> Actor | None:
    """Is this user the booking's provider, its customer, or neither?"""
    if user.provider_profile is not None and booking.provider_id == user.provider_profile.id:
        return "provider"
    if booking.customer_id == user.id:
        return "customer"
    return None


def _out(booking: Booking, actor: Actor) -> BookingOut:
    out = BookingOut.model_validate(booking)
    out.reviewed = booking.review is not None
    out.next_steps = next_steps(booking.status, actor)
    return out


def _get_mine(db: DbSession, booking_id: int, user: User) -> tuple[Booking, Actor]:
    booking = db.get(Booking, booking_id)
    actor = _actor(booking, user) if booking else None
    if actor is None:  # 404 rather than 403, so people can't probe other bookings
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Booking not found")
    return booking, actor


@router.post(
    "/bookings",
    response_model=BookingOut,
    status_code=status.HTTP_201_CREATED,
    responses={404: {"model": Message}},
    summary="Book a service",
)
def create_booking(payload: BookingCreate, user: CustomerUser, db: DbSession):
    service = db.scalar(visible_services().where(Service.id == payload.service_id))
    if service is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "This service isn't available to book right now")
    booking = Booking(
        **payload.model_dump(),
        customer_id=user.id,
        provider_id=service.provider_id,
        price_at_booking=service.price,  # later price changes don't affect this booking
    )
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return _out(booking, "customer")


@router.get("/bookings", response_model=list[BookingOut], summary="My bookings, or my jobs if I'm a provider")
def list_bookings(user: CurrentUser, db: DbSession, scope: Literal["active", "past", "all"] = "all"):
    profile = user.provider_profile
    if profile is not None:
        stmt, actor = select(Booking).where(Booking.provider_id == profile.id), "provider"
    else:
        stmt, actor = select(Booking).where(Booking.customer_id == user.id), "customer"
    bookings = list(db.scalars(stmt.order_by(Booking.created_at.desc(), Booking.id.desc())))
    if scope != "all":
        bookings = [b for b in bookings if (b.status in ACTIVE) == (scope == "active")]
    # Emergencies that still need action go to the top.
    bookings.sort(key=lambda b: not (b.urgency == Urgency.emergency and b.status in ACTIVE))
    return [_out(b, actor) for b in bookings]


@router.get("/bookings/{booking_id}", response_model=BookingOut, responses={404: {"model": Message}}, summary="One booking")
def get_booking(booking_id: int, user: CurrentUser, db: DbSession):
    booking, actor = _get_mine(db, booking_id, user)
    return _out(booking, actor)


@router.patch(
    "/bookings/{booking_id}/status",
    response_model=BookingOut,
    responses={400: {"model": Message}, 404: {"model": Message}},
    summary="Accept, decline, start, complete or cancel a booking",
)
def change_status(booking_id: int, payload: StatusChange, user: CurrentUser, db: DbSession):
    booking, actor = _get_mine(db, booking_id, user)
    check_move(booking.status, payload.status, actor)
    booking.status = payload.status
    db.commit()
    return _out(booking, actor)


@router.patch(
    "/providers/me/availability",
    response_model=Availability,
    responses={400: {"model": Message}},
    summary="Switch yourself on or off for new bookings",
)
def set_availability(payload: Availability, user: ProviderUser, db: DbSession):
    if user.provider_profile is None:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Set up your provider profile first")
    user.provider_profile.is_available = payload.is_available
    db.commit()
    return Availability(is_available=user.provider_profile.is_available)