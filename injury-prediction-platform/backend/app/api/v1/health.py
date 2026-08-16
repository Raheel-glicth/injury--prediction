"""Health and model metadata endpoints."""
from __future__ import annotations

from fastapi import APIRouter

from app.core.config import get_settings
from app.ml.prediction_service import get_prediction_service
from app.schemas.prediction import HealthResponse, ModelInfoResponse

router = APIRouter(tags=["system"])


@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    settings = get_settings()
    service = get_prediction_service()
    return HealthResponse(
        status="healthy" if service.is_loaded else "degraded",
        model_loaded=service.is_loaded,
        model_name=service.model_name if service.is_loaded else None,
        environment=settings.environment,
    )


@router.get("/model/info", response_model=ModelInfoResponse)
async def model_info() -> ModelInfoResponse:
    settings = get_settings()
    service = get_prediction_service()
    return ModelInfoResponse(
        model_name=service.model_name if service.is_loaded else "unavailable",
        version=settings.app_version,
        feature_count=service.n_features if service.is_loaded else 0,
        prediction_type="binary_classification",
        threshold=service.threshold if service.is_loaded else 0.0,
        risk_levels=["low", "medium", "high"],
        disclaimer=(
            "This is a model-generated injury-risk estimate based on training-load data. "
            "It is not a medical diagnosis."
        ),
    )
