"""Pydantic schemas for the prediction API.

The 208 model features are organized into conceptual groups for the UI.
The API accepts only the 22 base features (current week) from the user;
the backend ML service fills historical lag/delta features with NaN
and the pipeline's median imputer handles them exactly as in training.
"""
from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field, field_validator


# ---------------------------------------------------------------------------
# Input schema
# ---------------------------------------------------------------------------

class PredictionRequest(BaseModel):
    """Weekly training data for a single athlete.

    All 22 base features correspond to one week of running data.
    Missing lag/delta features are handled internally by the model's
    median imputer — do not expose this complexity to API consumers.
    """

    # --- Training Load ---
    total_kms: float = Field(..., ge=0, le=500, description="Total running distance this week (km)", alias="total kms")
    max_km_one_day: float = Field(..., ge=0, le=100, description="Longest single-day run this week (km)", alias="max km one day")
    total_km_z3_4: float = Field(..., ge=0, le=300, description="Distance in heart-rate zones 3-4 (km)", alias="total km Z3-4")
    total_km_z5_t1_t2: float = Field(..., ge=0, le=200, description="Distance in zones 5/T1/T2 — high intensity (km)", alias="total km Z5-T1-T2")
    total_km_z3_4_z5_t1_t2: float = Field(0.0, ge=0, le=400, description="Total high-intensity distance Z3-Z4-Z5-T1-T2 (km)", alias="total km Z3-Z4-Z5-T1-T2")
    nr_sessions: float = Field(..., ge=0, le=30, description="Number of running sessions this week", alias="nr. sessions")
    nr_tough_sessions: float = Field(0.0, ge=0, le=20, description="Sessions with effort in Z5, T1, or T2", alias="nr. tough sessions (effort in Z5, T1 or T2)")
    nr_days_interval: float = Field(0.0, ge=0, le=7, description="Days with interval training", alias="nr. days with interval session")

    # --- Recovery & Wellness ---
    nr_rest_days: float = Field(..., ge=0, le=7, description="Full rest days this week", alias="nr. rest days")
    avg_recovery: float = Field(..., ge=0, le=1, description="Average recovery score (0-1 scale)", alias="avg recovery")
    min_recovery: float = Field(0.0, ge=0, le=1, description="Worst recovery score this week", alias="min recovery")
    max_recovery: float = Field(1.0, ge=0, le=1, description="Best recovery score this week", alias="max recovery")

    # --- Performance / Exertion ---
    avg_exertion: float = Field(..., ge=0, le=1, description="Average exertion score (0-1 scale)", alias="avg exertion")
    min_exertion: float = Field(0.0, ge=0, le=1, description="Lowest exertion session this week", alias="min exertion")
    max_exertion: float = Field(0.0, ge=0, le=1, description="Highest exertion session this week", alias="max exertion")
    avg_training_success: float = Field(..., ge=0, le=1, description="Average training success score (0-1)", alias="avg training success")
    min_training_success: float = Field(0.0, ge=0, le=1, description="Lowest training success this week", alias="min training success")
    max_training_success: float = Field(1.0, ge=0, le=1, description="Highest training success this week", alias="max training success")

    # --- Supplementary Training ---
    nr_strength_trainings: float = Field(0.0, ge=0, le=14, description="Strength training sessions this week", alias="nr. strength trainings")
    total_hours_alt_training: float = Field(0.0, ge=0, le=40, description="Hours of alternative training (cycling, swimming, etc.)", alias="total hours alternative training")

    # --- Zone Z3-4 ---
    max_km_z3_4_one_day: float = Field(0.0, ge=0, le=100, description="Longest Z3-4 day (km)", alias="max km Z3-4 one day")
    max_km_z5_t1_t2_one_day: float = Field(0.0, ge=0, le=50, description="Longest Z5/T1/T2 day (km)", alias="max km Z5-T1-T2 one day")

    model_config = {"populate_by_name": True}

    def to_feature_dict(self) -> dict[str, Any]:
        """Convert to ML-ready feature dict using original column names."""
        return {
            "total kms": self.total_kms,
            "max km one day": self.max_km_one_day,
            "total km Z3-4": self.total_km_z3_4,
            "total km Z5-T1-T2": self.total_km_z5_t1_t2,
            "total km Z3-Z4-Z5-T1-T2": self.total_km_z3_4_z5_t1_t2,
            "nr. sessions": self.nr_sessions,
            "nr. tough sessions (effort in Z5, T1 or T2)": self.nr_tough_sessions,
            "nr. days with interval session": self.nr_days_interval,
            "nr. rest days": self.nr_rest_days,
            "avg recovery": self.avg_recovery,
            "min recovery": self.min_recovery,
            "max recovery": self.max_recovery,
            "avg exertion": self.avg_exertion,
            "min exertion": self.min_exertion,
            "max exertion": self.max_exertion,
            "avg training success": self.avg_training_success,
            "min training success": self.min_training_success,
            "max training success": self.max_training_success,
            "nr. strength trainings": self.nr_strength_trainings,
            "total hours alternative training": self.total_hours_alt_training,
            "max km Z3-4 one day": self.max_km_z3_4_one_day,
            "max km Z5-T1-T2 one day": self.max_km_z5_t1_t2_one_day,
        }


# ---------------------------------------------------------------------------
# Output schemas
# ---------------------------------------------------------------------------

class FeatureContribution(BaseModel):
    feature: str
    label: str
    importance: float
    value: float | None


class PredictionResponse(BaseModel):
    id: str
    prediction: int = Field(..., description="Binary prediction: 1 = elevated injury risk, 0 = normal")
    probability: float = Field(..., description="Model's estimated injury probability (0-1)")
    risk_level: str = Field(..., description="Risk category: low, medium, or high")
    model_version: str
    threshold_used: float
    top_factors: list[FeatureContribution] = Field(default_factory=list)
    created_at: str
    disclaimer: str = (
        "This is a model-generated risk estimate based on training load data, "
        "not a medical diagnosis. Consult a healthcare professional for clinical decisions."
    )


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool
    model_name: str | None = None
    environment: str


class ModelInfoResponse(BaseModel):
    model_name: str
    version: str
    feature_count: int
    prediction_type: str
    threshold: float
    risk_levels: list[str]
    disclaimer: str


# ---------------------------------------------------------------------------
# Athlete schemas
# ---------------------------------------------------------------------------

class AthleteCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    age: int | None = Field(None, ge=10, le=100)
    notes: str | None = Field(None, max_length=1000)


class AthleteUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=200)
    age: int | None = Field(None, ge=10, le=100)
    notes: str | None = None


class AthleteResponse(BaseModel):
    id: str
    name: str
    age: int | None
    notes: str | None
    created_at: str

    model_config = {"from_attributes": True}


class AthletePredictionSummary(BaseModel):
    id: str
    probability: float
    risk_level: str
    prediction: int
    model_version: str
    created_at: str


# ---------------------------------------------------------------------------
# Auth schemas
# ---------------------------------------------------------------------------

class UserCreate(BaseModel):
    email: str = Field(..., pattern=r"^[^@]+@[^@]+\.[^@]+$")
    password: str = Field(..., min_length=8, max_length=128)


class UserResponse(BaseModel):
    id: str
    email: str
    is_active: bool
    created_at: str

    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class LoginRequest(BaseModel):
    email: str
    password: str


# ---------------------------------------------------------------------------
# Error schema
# ---------------------------------------------------------------------------

class ErrorResponse(BaseModel):
    error: str
    detail: str | None = None
    request_id: str | None = None
