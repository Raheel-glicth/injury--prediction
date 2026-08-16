from __future__ import annotations

import json
from pathlib import Path

import joblib
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = ROOT / 'models' / 'best_model.pkl'
FEATURES_PATH = ROOT / 'models' / 'feature_columns.json'
MODEL_META_PATH = ROOT / 'models' / 'model_metadata.json'


def _load_model_artifacts():
    if not MODEL_PATH.exists():
        raise FileNotFoundError('Model artifact not found. Train the model before calling predict_injury().')
    model = joblib.load(MODEL_PATH)
    with FEATURES_PATH.open('r', encoding='utf-8') as handle:
        features = json.load(handle)
    with MODEL_META_PATH.open('r', encoding='utf-8') as handle:
        meta = json.load(handle)
    return model, features, meta


def predict_injury(features: dict) -> dict:
    model, features_list, meta = _load_model_artifacts()
    row = {k: features.get(k) for k in features_list}
    df = pd.DataFrame([row])
    prob = model.predict_proba(df)[0, 1]
    pred = int(prob >= meta['threshold'])
    risk_level = 'high' if pred == 1 else 'low'
    return {
        'injury_prediction': pred,
        'injury_probability': float(prob),
        'risk_level': risk_level,
    }
