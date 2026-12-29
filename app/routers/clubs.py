import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.deps import require_roles
from app.database import get_db
from app.models.club import Club
from app.models.user import User, UserRole
from app.schemas.club import ClubCreateRequest, ClubResponse

router = APIRouter(prefix="/clubs", tags=["Clubs"])


@router.get("", response_model=list[ClubResponse])
def list_clubs(db: Session = Depends(get_db)):
    clubs = db.scalars(select(Club).order_by(Club.name.asc())).all()
    return clubs


@router.get("/{club_id}", response_model=ClubResponse)
def get_club(club_id: uuid.UUID, db: Session = Depends(get_db)):
    club = db.get(Club, club_id)
    if not club:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Club not found",
        )
    return club


@router.post(
    "",
    response_model=ClubResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_club(
    payload: ClubCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.organizer, UserRole.admin)),
):
    existing = db.scalar(select(Club).where(Club.slug == payload.slug))
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A club with this slug already exists",
        )

    club = Club(
        name=payload.name,
        slug=payload.slug,
        description=payload.description,
        category=payload.category,
        owner_id=current_user.id,
    )
    db.add(club)
    db.commit()
    db.refresh(club)
    return club