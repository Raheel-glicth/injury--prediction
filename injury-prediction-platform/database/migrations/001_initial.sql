CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY,
    email VARCHAR(320) UNIQUE NOT NULL,
    hashed_password VARCHAR(256) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    is_superuser BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL
);

CREATE TABLE IF NOT EXISTS athletes (
    id UUID PRIMARY KEY,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(200) NOT NULL,
    age INTEGER,
    notes TEXT,
    created_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL
);

CREATE TABLE IF NOT EXISTS predictions (
    id UUID PRIMARY KEY,
    athlete_id UUID REFERENCES athletes(id) ON DELETE SET NULL,
    prediction INTEGER NOT NULL,
    probability DOUBLE PRECISION NOT NULL,
    risk_level VARCHAR(20) NOT NULL,
    model_version VARCHAR(100) NOT NULL,
    threshold_used DOUBLE PRECISION NOT NULL,
    input_features JSON NOT NULL,
    feature_contributions JSON,
    latency_ms DOUBLE PRECISION,
    request_id VARCHAR(64),
    created_at TIMESTAMPTZ NOT NULL
);

CREATE INDEX IF NOT EXISTS ix_users_email ON users(email);
CREATE INDEX IF NOT EXISTS ix_athletes_user_id ON athletes(user_id);
CREATE INDEX IF NOT EXISTS ix_predictions_athlete_id ON predictions(athlete_id);
