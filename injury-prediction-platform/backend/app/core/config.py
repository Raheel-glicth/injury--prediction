"""Application configuration loaded from environment variables."""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_name: str = "Injury Prediction Platform"
    app_version: str = "1.0.0"
    environment: str = "development"
    debug: bool = False
    secret_key: str = "change-me-in-production-use-a-long-random-string"
    allowed_origins: str = "http://localhost:3000"

    # Database
    database_url: str = "sqlite+aiosqlite:///./injury_prediction.db"

    # ML model
    model_path: str = ""  # Defaults to auto-detected path relative to project root
    features_path: str = ""
    model_metadata_path: str = ""

    # JWT Auth
    access_token_expire_minutes: int = 60 * 24  # 24 hours
    algorithm: str = "HS256"

    @property
    def ml_model_path(self) -> Path:
        if self.model_path:
            return Path(self.model_path)
        # Auto-detect: walk up from this file to find models/best_model.pkl
        here = Path(__file__).resolve()
        # backend/app/core/config.py -> project root is ../../.. from here
        # injury-prediction-platform/backend/app/core -> injury-prediction-platform/.. -> slleeppro
        candidates = [
            here.parents[4] / "models" / "best_model.pkl",  # slleeppro/models/
            here.parents[3] / "models" / "best_model.pkl",
            here.parents[2] / "models" / "best_model.pkl",
        ]
        for c in candidates:
            if c.exists():
                return c
        return here.parents[4] / "models" / "best_model.pkl"

    @property
    def ml_features_path(self) -> Path:
        if self.features_path:
            return Path(self.features_path)
        return self.ml_model_path.parent / "feature_columns.json"

    @property
    def ml_metadata_path(self) -> Path:
        if self.model_metadata_path:
            return Path(self.model_metadata_path)
        return self.ml_model_path.parent / "model_metadata.json"

    @property
    def cors_origins(self) -> list[str]:
        return [o.strip() for o in self.allowed_origins.split(",")]

    @property
    def is_production(self) -> bool:
        return self.environment.lower() == "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()
