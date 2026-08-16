import pytest

from tests.conftest import SAMPLE_PAYLOAD


@pytest.mark.asyncio
async def test_predict_success(client):
    response = await client.post("/api/v1/predictions", json=SAMPLE_PAYLOAD)
    assert response.status_code == 200
    body = response.json()
    assert body["prediction"] in (0, 1)
    assert 0 <= body["probability"] <= 1
    assert body["risk_level"] in ("low", "medium", "high")
    assert "model_version" in body
    assert "disclaimer" in body
    assert "will get injured" not in body["disclaimer"].lower()


@pytest.mark.asyncio
async def test_predict_missing_required(client):
    response = await client.post("/api/v1/predictions", json={"total kms": 10})
    assert response.status_code == 422
    assert "error" in response.json()


@pytest.mark.asyncio
async def test_predict_invalid_type(client):
    payload = {**SAMPLE_PAYLOAD, "total kms": "a lot"}
    response = await client.post("/api/v1/predictions", json=payload)
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_predict_out_of_range(client):
    payload = {**SAMPLE_PAYLOAD, "nr. rest days": 99}
    response = await client.post("/api/v1/predictions", json=payload)
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_predict_snake_case_aliases(client):
    payload = {
        "total_kms": 30,
        "max_km_one_day": 12,
        "total_km_z3_4": 8,
        "total_km_z5_t1_t2": 2,
        "nr_sessions": 5,
        "nr_rest_days": 2,
        "avg_recovery": 0.5,
        "avg_exertion": 0.4,
        "avg_training_success": 0.5,
    }
    response = await client.post("/api/v1/predictions", json=payload)
    assert response.status_code == 200
