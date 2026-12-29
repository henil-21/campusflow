import secrets
import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.database import get_db
from app.models.event import Event, EventStatus
from app.models.registration import Registration, SavedEvent
from app.models.user import User
from app.schemas.registration import RegistrationResponse, SavedEventResponse

router = APIRouter(tags=["Registrations & Saved Events"])


def _generate_ticket_code() -> str:
    return f"CF-{secrets.token_hex(4).upper()}"


@router.post(
    "/events/{event_id}/register",
    response_model=RegistrationResponse,
    status_code=status.HTTP_201_CREATED,
)
def register_for_event(
    event_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    event = db.get(Event, event_id)
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        )
    if event.status != EventStatus.published:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Event is not open for registration",
        )

    existing = db.scalar(
        select(Registration).where(
            Registration.user_id == current_user.id,
            Registration.event_id == event_id,
        )
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Already registered for this event",
        )

    current_count = db.scalar(
        select(func.count(Registration.id)).where(
            Registration.event_id == event_id
        )
    )
    if current_count is not None and current_count >= event.capacity:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Event has reached full capacity",
        )

    registration = Registration(
        user_id=current_user.id,
        event_id=event_id,
        ticket_code=_generate_ticket_code(),
    )
    db.add(registration)
    db.commit()
    db.refresh(registration)
    return registration


@router.get("/registrations/me", response_model=list[RegistrationResponse])
def list_my_registrations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    stmt = select(Registration).where(Registration.user_id == current_user.id)
    return db.scalars(stmt).all()


@router.delete(
    "/events/{event_id}/register",
    status_code=status.HTTP_204_NO_CONTENT,
)
def cancel_registration(
    event_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    registration = db.scalar(
        select(Registration).where(
            Registration.user_id == current_user.id,
            Registration.event_id == event_id,
        )
    )
    if not registration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Registration not found",
        )

    db.delete(registration)
    db.commit()


@router.post(
    "/events/{event_id}/save",
    response_model=SavedEventResponse,
    status_code=status.HTTP_201_CREATED,
)
def save_event(
    event_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    event = db.get(Event, event_id)
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        )

    existing = db.scalar(
        select(SavedEvent).where(
            SavedEvent.user_id == current_user.id,
            SavedEvent.event_id == event_id,
        )
    )
    if existing:
        return existing

    saved = SavedEvent(user_id=current_user.id, event_id=event_id)
    db.add(saved)
    db.commit()
    db.refresh(saved)
    return saved


@router.get("/saved-events/me", response_model=list[SavedEventResponse])
def list_my_saved_events(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    stmt = (
        select(SavedEvent)
        .where(SavedEvent.user_id == current_user.id)
        .order_by(SavedEvent.created_at.desc())
    )
    return db.scalars(stmt).all()


@router.delete(
    "/events/{event_id}/save",
    status_code=status.HTTP_204_NO_CONTENT,
)
def unsave_event(
    event_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    saved = db.scalar(
        select(SavedEvent).where(
            SavedEvent.user_id == current_user.id,
            SavedEvent.event_id == event_id,
        )
    )
    if not saved:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Saved event not found",
        )

    db.delete(saved)
    db.commit()