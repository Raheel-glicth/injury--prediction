# API contract

Base URL: `http://localhost:8000`

Interactive docs: [http://localhost:8000/docs](http://localhost:8000/docs)

## System

### `GET /api/v1/health`

Returns service liveness and whether the trained model is loaded.

### `GET /api/v1/model/info`

Safe model metadata: name, version, feature count, prediction type, threshold.

## Predictions

### `POST /api/v1/predictions`

Validates weekly training features, runs the loaded model once, applies the trained threshold (`0.05`), and returns:

- `prediction` — `1` if probability is at or above threshold
- `probability` — model P(injury)
- `risk_level` — `low` / `medium` / `high` relative to that threshold
- `model_version`
- `top_factors` — permutation-importance labels from the existing evaluation artifacts
- `disclaimer`

Optional query: `athlete_id` (requires `Authorization: Bearer <token>`).

## Auth

- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `GET /api/v1/auth/me`

## Athletes

All athlete routes require a bearer token.

- `GET /api/v1/athletes`
- `POST /api/v1/athletes`
- `GET /api/v1/athletes/{id}`
- `PATCH /api/v1/athletes/{id}`
- `DELETE /api/v1/athletes/{id}`
- `GET /api/v1/athletes/{id}/predictions`
