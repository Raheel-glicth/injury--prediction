# Injury Prediction for Competitive Runners

This project is the Phase 1 machine-learning pipeline for predicting injury risk in competitive runners using the provided masked time-series dataset.

## Scope

This phase is limited to ML-only work:

- dataset inspection and task definition
- leakage audit
- EDA and target understanding
- validation strategy
- baseline and tree-model training
- explainability and error analysis
- artifact saving for later backend use

It does not include frontend, API, database, or deployment.

## Project structure

- data/raw: untouched source CSV files
- data/processed: cleaned dataset outputs
- reports/eda: exploratory analysis and figures
- reports/evaluation: validation summary and metrics
- src/data: dataset loading and status utilities
- src/models: training and prediction scripts
- models: saved model artifacts
- configs: training configuration

## Raw dataset

The raw dataset is copied to data/raw and is never modified in place.

Primary modeling dataset:

- week_approach_maskedID_timeseries.csv

This file contains repeated athlete-level weekly observations with the actual binary target column `injury` and masked athlete IDs.

## Quick start

1. Create and activate a virtual environment.
2. Install dependencies:
   pip install -r requirements.txt
3. Train the pipeline:
   python src/models/train_injury_model.py
4. Run a prediction example:
   python -c "from src.models.predictor import predict_injury; print(predict_injury({'total kms': 30, 'avg recovery': 0.18, 'avg exertion': 0.1}))"

## API server

The production API (versioned, with JWT auth, persistence, and Docker) lives in `injury-prediction-platform/`. See its `README.md` and `docs/api.md`.

A minimal preview API also exists at `src/api/app.py` (Phase 1 artifact, unversioned):

```bash
python -m uvicorn src.api.app:app --host 0.0.0.0 --port 8000
```

Example request payload (both APIs accept this shape):

```json
{
  "total kms": 30,
  "avg recovery": 0.18,
  "avg exertion": 0.1,
  "max km one day": 15,
  "nr. sessions": 5,
  "nr. rest days": 2,
  "total km Z3-4": 10,
  "total km Z5-T1-T2": 0.5,
  "nr. strength trainings": 2,
  "avg training success": 0.1
}
```

## Model artifacts

The training script saves:

- best model
- preprocessing pipeline
- selected feature list
- threshold
- evaluation metrics
- feature importance summary
- prediction helper

## Important notes

- The dataset uses a binary injury target with severe class imbalance.
- The athlete identifier is a grouping variable; athlete-level splits are used to prevent leakage.
- The weekly file is used as the primary modeling table because it captures repeated runner observations without introducing obvious post-injury leakage.
