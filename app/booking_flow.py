from typing import Literal

from fastapi import HTTPException, status

from app.models import BookingStatus as S

Actor = Literal["customer", "provider"]

# Who can move a booking from one status to the next.
MOVES: dict[Actor, dict[S, list[S]]] = {
    "provider": {
        S.pending: [S.accepted, S.declined],
        S.accepted: [S.in_progress],
        S.in_progress: [S.completed],
    },
    "customer": {
        S.pending: [S.cancelled],
        S.accepted: [S.cancelled],
    },
}

ACTIVE = {S.pending, S.accepted, S.in_progress}


def next_steps(current: S, actor: Actor) -> list[S]:
    return MOVES[actor].get(current, [])


def check_move(current: S, new: S, actor: Actor) -> None:
    allowed = next_steps(current, actor)
    if new not in allowed:
        options = ", ".join(s.value for s in allowed) or "nothing (this booking is closed)"
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            f"A {current.value} booking can't be changed to {new.value} by the {actor}. Allowed: {options}",
        )
