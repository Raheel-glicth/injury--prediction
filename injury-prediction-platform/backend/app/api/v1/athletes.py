"""Athlete CRUD and prediction history."""
from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.orm import User
from app.schemas.prediction import (
    AthleteCreate,
    AthletePredictionSummary,
    AthleteResponse,
    AthleteUpdate,
)
from app.services.athlete_service import (
    create_athlete,
    delete_athlete,
    get_athlete,
    list_athletes,
    list_predictions,
    update_athlete,
)

router = APIRouter(prefix="/athletes", tags=["athletes"])


def _athlete_out(athlete) -> AthleteResponse:
    return AthleteResponse(
        id=str(athlete.id),
        name=athlete.name,
        age=athlete.age,
        notes=athlete.notes,
        created_at=athlete.created_at.isoformat(),
    )


@router.get("", response_model=list[AthleteResponse])
async def get_athletes(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[AthleteResponse]:
    athletes = await list_athletes(db, user)
    return [_athlete_out(a) for a in athletes]


@router.post("", response_model=AthleteResponse, status_code=201)
async def post_athlete(
    payload: AthleteCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> AthleteResponse:
    athlete = await create_athlete(db, user, payload.name, payload.age, payload.notes)
    return _athlete_out(athlete)


@router.get("/{athlete_id}", response_model=AthleteResponse)
async def get_one_athlete(
    athlete_id: UUID,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> AthleteResponse:
    athlete = await get_athlete(db, user, athlete_id)
    return _athlete_out(athlete)


@router.patch("/{athlete_id}", response_model=AthleteResponse)
async def patch_athlete(
    athlete_id: UUID,
    payload: AthleteUpdate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> AthleteResponse:
    athlete = await update_athlete(db, user, athlete_id, payload.name, payload.age, payload.notes)
    return _athlete_out(athlete)


@router.delete("/{athlete_id}", status_code=204, response_class=Response, response_model=None)
async def remove_athlete(
    athlete_id: UUID,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> None:
    await delete_athlete(db, user, athlete_id)


@router.get("/{athlete_id}/predictions", response_model=list[AthletePredictionSummary])
async def get_athlete_predictions(
    athlete_id: UUID,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[AthletePredictionSummary]:
    records = await list_predictions(db, user, athlete_id)
    return [
        AthletePredictionSummary(
            id=str(r.id),
            probability=r.probability,
            risk_level=r.risk_level,
            prediction=r.prediction,
            model_version=r.model_version,
            created_at=r.created_at.isoformat(),
        )
        for r in records
    ]
