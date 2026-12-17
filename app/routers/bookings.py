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


def _out(booking: Booking, actor: Actor) -> BookingOut:
    out = BookingOut.model_validate(booking)
    out.reviewed = booking.review is not None
    out.next_steps = next_steps(booking.status, actor)
    return out


def _get_mine(db: DbSession, booking_id: int, user: User) -> tuple[Booking, Actor]:
    booking = db.get(Booking, booking_id)
    if booking is not None:
        if user.provider_profile is not None and booking.provider_id == user.provider_profile.id:
            return booking, "provider"
        if booking.customer_id == user.id:
            return booking, "customer"
    # Someone else's booking gets a 404 too, so nobody can tell it exists.
    raise HTTPException(status.HTTP_404_NOT_FOUND, "Booking not found")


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
        price_at_booking=service.price,
    )
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return _out(booking, "customer")


@router.get("/bookings", response_model=list[BookingOut], summary="My bookings, or my jobs if I'm a provider")
def list_bookings(user: CurrentUser, db: DbSession, scope: Literal["active", "past", "all"] = "all"):
    if user.provider_profile is not None:
        actor, condition = "provider", Booking.provider_id == user.provider_profile.id
    else:
        actor, condition = "customer", Booking.customer_id == user.id
    bookings = db.scalars(select(Booking).where(condition).order_by(Booking.created_at.desc(), Booking.id.desc())).all()
    if scope != "all":
        bookings = [b for b in bookings if (b.status in ACTIVE) == (scope == "active")]
    # Emergencies that still need attention go to the top.
    bookings = sorted(bookings, key=lambda b: not (b.urgency == Urgency.emergency and b.status in ACTIVE))
    return [_out(b, actor) for b in bookings]


@router.get("/bookings/{booking_id}", response_model=BookingOut, responses={404: {"model": Message}}, summary="One booking")
def get_booking(booking_id: int, user: CurrentUser, db: DbSession):
    return _out(*_get_mine(db, booking_id, user))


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
    return payload
