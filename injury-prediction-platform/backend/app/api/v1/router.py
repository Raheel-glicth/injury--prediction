"""API v1 router."""
from fastapi import APIRouter

from app.api.v1 import athletes, auth, health, predictions

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(athletes.router)
api_router.include_router(predictions.router)
