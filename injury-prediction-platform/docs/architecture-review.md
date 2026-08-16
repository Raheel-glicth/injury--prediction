# Architecture review

## What is in place

- Existing `HistGradientBoosting` pipeline is loaded once at backend startup.
- Frontend never touches `best_model.pkl`.
- PostgreSQL schema (and SQLite for local/dev) persists users, athletes, and predictions.
- JWT auth, hashed passwords, CORS allowlist, rate limiting, request IDs, and structured logs.

## Technical debt

- Lag/delta/roll features are imputed by the training-time median imputer when a user submits only the current week. That matches the existing predictor, but richer history ingestion would improve fidelity.
- Explainability is global permutation importance, not instance-level SHAP.
- In-memory rate limiting is per-process and resets on restart.
- SQLite is the default local store; Docker Compose uses PostgreSQL.

## Security notes

- Secrets come from environment variables. Do not commit `.env`.
- Change `SECRET_KEY` and database passwords before any shared deployment.
- Stack traces are not returned to clients.
- Model files are not served by the frontend.

## Scalability limits

- Single backend process holds the model in memory (appropriate for this model size).
- No background job queue; predictions are synchronous and typically sub-second.
- Horizontal scale needs a shared PostgreSQL instance and a shared secret for JWT.
