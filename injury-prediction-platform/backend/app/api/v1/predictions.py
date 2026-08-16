"""Injury-risk prediction endpoint."""
from __future__ import annotations

import time
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_optional_user
from app.core.config import get_settings
from app.core.database import get_db
from app.core.exceptions import ModelUnavailableError, UnauthorizedError
from app.core.logging import get_logger, request_id_var
from app.ml.prediction_service import get_prediction_service
from app.models.orm import User
from app.schemas.prediction import FeatureContribution, PredictionRequest, PredictionResponse
from app.services.athlete_service import get_athlete, save_prediction

router = APIRouter(tags=["predictions"])
logger = get_logger(__name__)


@router.post("/predictions", response_model=PredictionResponse)
async def create_prediction(
    payload: PredictionRequest,
    athlete_id: UUID | None = Query(default=None, description="Optional athlete to attach this prediction to"),
    user: User | None = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
) -> PredictionResponse:
    service = get_prediction_service()
    if not service.is_loaded:
        raise ModelUnavailableError()

    if athlete_id is not None:
        if user is None:
            raise UnauthorizedError("Authentication required to attach a prediction to an athlete")
        await get_athlete(db, user, athlete_id)

    features = payload.to_feature_dict()
    t0 = time.perf_counter()
    prediction, probability, risk_level = service.predict(features)
    latency_ms = (time.perf_counter() - t0) * 1000
    factors = service.explain(features, top_n=8)
    settings = get_settings()

    record = await save_prediction(
        db,
        athlete_id=athlete_id if user is not None else None,
        prediction=prediction,
        probability=probability,
        risk_level=risk_level,
        model_version=f"{service.model_name}-v{settings.app_version}",
        threshold_used=service.threshold,
        input_features=features,
        feature_contributions=factors,
        latency_ms=latency_ms,
        request_id=request_id_var.get(""),
    )

    logger.info(
        "prediction_persisted",
        prediction_id=str(record.id),
        risk_level=risk_level,
        latency_ms=round(latency_ms, 2),
        model_version=record.model_version,
    )

    return PredictionResponse(
        id=str(record.id),
        prediction=prediction,
        probability=round(probability, 6),
        risk_level=risk_level,
        model_version=record.model_version,
        threshold_used=service.threshold,
        top_factors=[FeatureContribution(**f) for f in factors],
        created_at=record.created_at.isoformat(),
    )
