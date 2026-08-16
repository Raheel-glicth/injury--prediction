"""Athlete and prediction persistence."""
from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.exceptions import ForbiddenError, NotFoundError
from app.models.orm import Athlete, Prediction, User


async def create_athlete(db: AsyncSession, user: User, name: str, age: int | None, notes: str | None) -> Athlete:
    athlete = Athlete(user_id=user.id, name=name.strip(), age=age, notes=notes)
    db.add(athlete)
    await db.flush()
    await db.refresh(athlete)
    return athlete


async def list_athletes(db: AsyncSession, user: User) -> list[Athlete]:
    result = await db.execute(
        select(Athlete).where(Athlete.user_id == user.id).order_by(Athlete.created_at.desc())
    )
    return list(result.scalars().all())


async def get_athlete(db: AsyncSession, user: User, athlete_id: UUID) -> Athlete:
    result = await db.execute(select(Athlete).where(Athlete.id == athlete_id))
    athlete = result.scalar_one_or_none()
    if athlete is None:
        raise NotFoundError("Athlete not found")
    if athlete.user_id != user.id:
        raise ForbiddenError()
    return athlete


async def update_athlete(
    db: AsyncSession,
    user: User,
    athlete_id: UUID,
    name: str | None,
    age: int | None,
    notes: str | None,
) -> Athlete:
    athlete = await get_athlete(db, user, athlete_id)
    if name is not None:
        athlete.name = name.strip()
    if age is not None:
        athlete.age = age
    if notes is not None:
        athlete.notes = notes
    await db.flush()
    await db.refresh(athlete)
    return athlete


async def delete_athlete(db: AsyncSession, user: User, athlete_id: UUID) -> None:
    athlete = await get_athlete(db, user, athlete_id)
    await db.delete(athlete)


async def save_prediction(
    db: AsyncSession,
    *,
    athlete_id: UUID | None,
    prediction: int,
    probability: float,
    risk_level: str,
    model_version: str,
    threshold_used: float,
    input_features: dict,
    feature_contributions: list | None,
    latency_ms: float | None,
    request_id: str | None,
) -> Prediction:
    record = Prediction(
        athlete_id=athlete_id,
        prediction=prediction,
        probability=probability,
        risk_level=risk_level,
        model_version=model_version,
        threshold_used=threshold_used,
        input_features=input_features,
        feature_contributions=feature_contributions,
        latency_ms=latency_ms,
        request_id=request_id,
    )
    db.add(record)
    await db.flush()
    await db.refresh(record)
    return record


async def list_predictions(db: AsyncSession, user: User, athlete_id: UUID) -> list[Prediction]:
    await get_athlete(db, user, athlete_id)
    result = await db.execute(
        select(Prediction)
        .where(Prediction.athlete_id == athlete_id)
        .order_by(Prediction.created_at.desc())
    )
    return list(result.scalars().all())


async def latest_prediction(db: AsyncSession, athlete_id: UUID) -> Prediction | None:
    result = await db.execute(
        select(Prediction)
        .where(Prediction.athlete_id == athlete_id)
        .order_by(Prediction.created_at.desc())
        .limit(1)
    )
    return result.scalar_one_or_none()
