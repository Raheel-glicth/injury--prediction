"""Pytest fixtures using an in-memory SQLite database."""
from __future__ import annotations

import os
from collections.abc import AsyncGenerator

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")
os.environ.setdefault("SECRET_KEY", "test-secret-key-not-for-production")
os.environ.setdefault("ENVIRONMENT", "test")

from app.core.database import Base, get_db
from app.main import create_app
from app.ml.prediction_service import InjuryPredictionService, get_prediction_service


class FakePredictionService:
    is_loaded = True
    model_name = "HistGradientBoosting"
    n_features = 208
    threshold = 0.05

    def load(self) -> None:
        return None

    def predict(self, features: dict) -> tuple[int, float, str]:
        total = float(features.get("total kms") or 0)
        recovery = float(features.get("avg recovery") or 0.5)
        prob = min(0.99, max(0.001, (total / 200) * (1 - recovery) + 0.02))
        pred = int(prob >= self.threshold)
        risk = "high" if pred else ("medium" if prob >= self.threshold * 0.5 else "low")
        return pred, prob, risk

    def explain(self, features: dict, top_n: int = 10) -> list[dict]:
        return [
            {
                "feature": "total kms",
                "label": "Total weekly distance (km)",
                "importance": 0.21,
                "value": features.get("total kms"),
            }
        ]


@pytest.fixture
def fake_ml(monkeypatch):
    fake = FakePredictionService()

    def _get():
        return fake

    monkeypatch.setattr("app.ml.prediction_service.get_prediction_service", _get)
    monkeypatch.setattr("app.api.v1.predictions.get_prediction_service", _get)
    monkeypatch.setattr("app.api.v1.health.get_prediction_service", _get)
    monkeypatch.setattr("app.main.get_prediction_service", _get)
    return fake


@pytest_asyncio.fixture
async def client(fake_ml) -> AsyncGenerator[AsyncClient, None]:
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async def override_db():
        async with factory() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise

    app = create_app()
    app.dependency_overrides[get_db] = override_db

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

    await engine.dispose()


SAMPLE_PAYLOAD = {
    "total kms": 42.0,
    "max km one day": 16.0,
    "total km Z3-4": 12.0,
    "total km Z5-T1-T2": 4.0,
    "nr. sessions": 6,
    "nr. rest days": 1,
    "avg recovery": 0.45,
    "avg exertion": 0.55,
    "avg training success": 0.6,
    "nr. strength trainings": 2,
}
