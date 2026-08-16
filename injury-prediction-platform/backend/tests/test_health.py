import pytest


@pytest.mark.asyncio
async def test_health(client):
    response = await client.get("/api/v1/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "healthy"
    assert body["model_loaded"] is True
    assert "environment" in body


@pytest.mark.asyncio
async def test_model_info(client):
    response = await client.get("/api/v1/model/info")
    assert response.status_code == 200
    body = response.json()
    assert body["model_name"] == "HistGradientBoosting"
    assert body["feature_count"] == 208
    assert body["prediction_type"] == "binary_classification"
    assert body["threshold"] == 0.05
    assert "medical" in body["disclaimer"].lower() or "diagnosis" in body["disclaimer"].lower()
