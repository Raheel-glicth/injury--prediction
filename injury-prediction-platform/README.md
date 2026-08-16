# Injury Prediction Platform

Production-style application around the existing competitive-runner injury model.

The UI and API estimate injury **risk**. They do **not** diagnose injury and do **not** claim that an athlete will get injured.

## Architecture

```text
Next.js UI
   ↓ HTTP
FastAPI (/api/v1)
   ↓ Pydantic validation
InjuryPredictionService  (model loaded once)
   ↓ existing sklearn pipeline
PostgreSQL / SQLite
```

The browser never loads `models/best_model.pkl`.

## Existing ML system

| Item | Value |
| --- | --- |
| Artifact | `../models/best_model.pkl` |
| Features | `../models/feature_columns.json` (208 columns) |
| Metadata | `../models/model_metadata.json` |
| Model | HistGradientBoosting in a median-imputer pipeline |
| Threshold | `0.05` (max-F1 on the imbalanced holdout) |
| Output | probability, binary class vs threshold, risk band |
| Explainability | permutation importance from `reports/evaluation/` |

Holdout metrics (from Phase 1 evaluation):

- Precision 0.57 · Recall 0.96 · F1 0.72 · ROC-AUC 0.98

## Local run (no Docker)

From this folder:

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

In another terminal:

```bash
cd frontend
npm install
npm run dev
```

- App: http://localhost:3000
- API: http://localhost:8000
- OpenAPI: http://localhost:8000/docs

Local backend defaults to SQLite (`injury_prediction.db`) so you can start without PostgreSQL.

### Database migrations

Schema changes are managed with Alembic (see `backend/alembic/`). Run them after installing dependencies:

```bash
cd backend
alembic upgrade head
```

`alembic upgrade head` works against both the SQLite dev database and the PostgreSQL
`DATABASE_URL` used by Docker Compose. The app also calls `create_all` at startup as a
convenience, but migrations are the canonical schema source.

To create a new migration after changing `app/models/orm.py`:

```bash
alembic revision --autogenerate -m "describe the change"
alembic upgrade head
```

## Docker Compose

Set `SECRET_KEY` and `POSTGRES_PASSWORD` in a local `.env` (see `.env.example`). Then from this folder:

```bash
docker compose up --build
```

## Environment variables

| Variable | Purpose |
| --- | --- |
| `DATABASE_URL` | SQLAlchemy URL |
| `SECRET_KEY` | JWT signing key |
| `ENVIRONMENT` | `development` / `production` |
| `ALLOWED_ORIGINS` | CORS allowlist |
| `MODEL_PATH` | Optional override for `best_model.pkl` |
| `NEXT_PUBLIC_API_URL` | Frontend API base URL |

## API

See `docs/api.md`. Implemented routes:

- `POST /api/v1/predictions`
- `GET /api/v1/health`
- `GET /api/v1/model/info`
- `GET/POST /api/v1/athletes`
- `GET /api/v1/athletes/{id}`
- `GET /api/v1/athletes/{id}/predictions`
- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`

## Testing

```bash
cd backend
pytest
```

```bash
cd frontend
npm test
```

## Deployment notes

- Run backend behind HTTPS with a real `SECRET_KEY`.
- Point `DATABASE_URL` at managed PostgreSQL.
- Keep model artifacts off public object storage / static routes.
- Frontend talks only to the API.

## Limitations

Predictions depend on the weekly training dataset used to train the model. Missing historical lag features are filled by the pipeline imputer. Treat every output as a probabilistic coaching signal, not clinical advice.
