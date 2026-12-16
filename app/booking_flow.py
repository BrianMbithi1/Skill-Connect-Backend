from typing import Literal

from fastapi import HTTPException, status

from app.models import BookingStatus as S

Actor = Literal["customer", "provider"]

MOVES: dict[Actor, dict[S, set[S]]] = {
    "provider": {
        S.pending: {S.accepted, S.declined},
        S.accepted: {S.in_progress},
        S.in_progress: {S.completed},
    },
    "customer": {
        S.pending: {S.cancelled},
        S.accepted: {S.cancelled},
    },
}

ACTIVE = {S.pending, S.accepted, S.in_progress}  # everything else counts as "past"

# A fixed order so buttons always appear the same way round.
_ORDER = [S.accepted, S.declined, S.in_progress, S.completed, S.cancelled]


def next_steps(current: S, actor: Actor) -> list[S]:
    allowed = MOVES[actor].get(current, set())
    return [s for s in _ORDER if s in allowed]


def check_move(current: S, new: S, actor: Actor) -> None:
    """Raise a clear 400 error if `actor` can't move the booking from `current` to `new`."""
    allowed = next_steps(current, actor)
    if new not in allowed:
        options = ", ".join(s.value for s in allowed) or "nothing (this booking is closed)"
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            f"A {current.value} booking can't be changed to {new.value} by the {actor}. Allowed: {options}",
        )