"""Injury Prediction ML Service.

Loads model artifacts once at startup and exposes prediction,
probability, and permutation-importance-based explainability.
"""
from __future__ import annotations

import json
import time
from pathlib import Path
from threading import Lock
from typing import Any

import joblib
import numpy as np
import pandas as pd

from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)

# Mapping from internal feature name to human-readable label used in UI
_FEATURE_LABELS: dict[str, str] = {
    "max km one day.2_delta1": "Change in peak daily distance (4w ago)",
    "max km one day.1_delta1": "Change in peak daily distance (2w ago)",
    "max exertion_delta1": "Change in max exertion (current vs prior week)",
    "nr. rest days_delta1": "Change in rest days",
    "max km one day_delta1": "Change in peak daily distance (current week)",
    "max exertion.1_delta1": "Change in max exertion (2w ago)",
    "min recovery.1_delta1": "Change in min recovery (2w ago)",
    "nr. days with interval session.2_delta1": "Change in interval sessions (4w ago)",
    "nr. rest days.2_delta1": "Change in rest days (4w ago)",
    "min exertion_delta1": "Change in min exertion",
    "total kms": "Total weekly distance (km)",
    "avg recovery": "Average recovery score",
    "avg exertion": "Average exertion score",
    "max km one day": "Max distance in a single day (km)",
    "nr. sessions": "Number of training sessions",
    "nr. rest days": "Number of rest days",
    "total km Z3-4": "Distance in heart-rate zones 3-4 (km)",
    "total km Z5-T1-T2": "Distance in zones 5/T1/T2 (km)",
    "nr. strength trainings": "Strength training sessions",
    "avg training success": "Average training success rating",
}

_RISK_THRESHOLDS = {
    "low": (0.0, 0.33),
    "medium": (0.33, 0.66),
    "high": (0.66, 1.01),
}


def _classify_risk(probability: float, threshold: float) -> str:
    """Classify risk level using the model's calibrated threshold.

    At threshold the model predicts injury (pred=1). We use
    relative position to threshold to label low/medium/high.
    """
    if probability < threshold * 0.5:
        return "low"
    if probability < threshold:
        return "medium"
    return "high"


class InjuryPredictionService:
    """Thread-safe singleton service for injury risk prediction."""

    _instance: InjuryPredictionService | None = None
    _lock: Lock = Lock()

    def __new__(cls) -> InjuryPredictionService:
        with cls._lock:
            if cls._instance is None:
                instance = super().__new__(cls)
                instance._initialized = False
                cls._instance = instance
        return cls._instance

    def __init__(self) -> None:
        if self._initialized:
            return
        self._model = None
        self._feature_list: list[str] = []
        self._metadata: dict[str, Any] = {}
        self._permutation_importance: dict[str, float] = {}
        self._load_error: str | None = None
        self._initialized = True

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    def load(self) -> None:
        """Load model artifacts from disk. Called once at application startup."""
        settings = get_settings()
        model_path = settings.ml_model_path
        features_path = settings.ml_features_path
        metadata_path = settings.ml_metadata_path

        logger.info("Loading ML model artifacts", model_path=str(model_path))

        try:
            if not model_path.exists():
                raise FileNotFoundError(f"Model file not found: {model_path}")

            self._model = joblib.load(model_path)

            with features_path.open("r", encoding="utf-8") as fh:
                self._feature_list = json.load(fh)

            with metadata_path.open("r", encoding="utf-8") as fh:
                self._metadata = json.load(fh)

            # Load permutation importance if available
            importance_path = model_path.parent.parent / "reports" / "evaluation" / "permutation_importance.csv"
            if importance_path.exists():
                import csv
                with importance_path.open("r", encoding="utf-8") as fh:
                    reader = csv.DictReader(fh)
                    self._permutation_importance = {
                        row["feature"]: float(row["importance_mean"])
                        for row in reader
                        if float(row["importance_mean"]) > 0
                    }

            self._load_error = None
            logger.info(
                "ML model loaded successfully",
                model_name=self._metadata.get("best_model_name"),
                n_features=len(self._feature_list),
                threshold=self._metadata.get("threshold"),
            )
        except Exception as exc:
            self._load_error = str(exc)
            logger.error("Failed to load ML model", error=str(exc))
            raise

    # ------------------------------------------------------------------
    # Properties
    # ------------------------------------------------------------------

    @property
    def is_loaded(self) -> bool:
        return self._model is not None and self._load_error is None

    @property
    def threshold(self) -> float:
        return float(self._metadata.get("threshold", 0.05))

    @property
    def model_name(self) -> str:
        return self._metadata.get("best_model_name", "Unknown")

    @property
    def n_features(self) -> int:
        return len(self._feature_list)

    @property
    def metadata(self) -> dict[str, Any]:
        return dict(self._metadata)

    # ------------------------------------------------------------------
    # Prediction
    # ------------------------------------------------------------------

    def _build_input_frame(self, features: dict[str, Any]) -> pd.DataFrame:
        """Build a single-row DataFrame with all expected feature columns.

        Missing features are filled with NaN; the pipeline's median
        imputer handles them identically to training.
        """
        row = {col: features.get(col) for col in self._feature_list}
        return pd.DataFrame([row])

    def predict_probability(self, features: dict[str, Any]) -> float:
        """Return the injury probability (0-1) for the given feature dict."""
        if not self.is_loaded:
            raise RuntimeError("Model is not loaded")
        df = self._build_input_frame(features)
        prob = float(self._model.predict_proba(df)[0, 1])
        return prob

    def predict(self, features: dict[str, Any]) -> tuple[int, float, str]:
        """Return (prediction, probability, risk_level)."""
        t0 = time.perf_counter()
        prob = self.predict_probability(features)
        pred = int(prob >= self.threshold)
        risk = _classify_risk(prob, self.threshold)
        latency_ms = (time.perf_counter() - t0) * 1000
        logger.info(
            "Prediction generated",
            probability=round(prob, 4),
            prediction=pred,
            risk_level=risk,
            latency_ms=round(latency_ms, 2),
        )
        return pred, prob, risk

    def explain(self, features: dict[str, Any], top_n: int = 10) -> list[dict[str, Any]]:
        """Return top feature contributions based on permutation importance.

        Note: This uses global permutation importance, not instance-level
        SHAP values. Values reflect average contribution to model performance.
        """
        if not self._permutation_importance:
            return []

        # Filter to features that were actually provided and have importance
        result = []
        for feat, importance in sorted(
            self._permutation_importance.items(), key=lambda x: x[1], reverse=True
        )[:top_n]:
            value = features.get(feat)
            result.append({
                "feature": feat,
                "label": _FEATURE_LABELS.get(feat, feat),
                "importance": round(importance, 4),
                "value": value,
            })
        return result


# Module-level singleton accessor
_service: InjuryPredictionService | None = None


def get_prediction_service() -> InjuryPredictionService:
    global _service
    if _service is None:
        _service = InjuryPredictionService()
    return _service
