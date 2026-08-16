import pytest


async def _register_and_login(client, email="coach@example.com"):
    reg = await client.post("/api/v1/auth/register", json={"email": email, "password": "securepass1"})
    assert reg.status_code == 201
    login = await client.post("/api/v1/auth/login", json={"email": email, "password": "securepass1"})
    assert login.status_code == 200
    return login.json()["access_token"]


@pytest.mark.asyncio
async def test_register_duplicate(client):
    payload = {"email": "dup@example.com", "password": "securepass1"}
    first = await client.post("/api/v1/auth/register", json=payload)
    second = await client.post("/api/v1/auth/register", json=payload)
    assert first.status_code == 201
    assert second.status_code == 409


@pytest.mark.asyncio
async def test_login_wrong_password(client):
    await client.post("/api/v1/auth/register", json={"email": "a@b.com", "password": "securepass1"})
    res = await client.post("/api/v1/auth/login", json={"email": "a@b.com", "password": "wrongpass1"})
    assert res.status_code == 401


@pytest.mark.asyncio
async def test_athletes_require_auth(client):
    res = await client.get("/api/v1/athletes")
    assert res.status_code == 401


@pytest.mark.asyncio
async def test_athlete_crud_and_history(client):
    token = await _register_and_login(client)
    headers = {"Authorization": f"Bearer {token}"}

    created = await client.post(
        "/api/v1/athletes",
        json={"name": "Alex Runner", "age": 28},
        headers=headers,
    )
    assert created.status_code == 201
    athlete_id = created.json()["id"]

    listed = await client.get("/api/v1/athletes", headers=headers)
    assert listed.status_code == 200
    assert len(listed.json()) == 1

    pred = await client.post(
        f"/api/v1/predictions?athlete_id={athlete_id}",
        json={
            "total kms": 50,
            "max km one day": 18,
            "total km Z3-4": 14,
            "total km Z5-T1-T2": 5,
            "nr. sessions": 7,
            "nr. rest days": 0,
            "avg recovery": 0.2,
            "avg exertion": 0.8,
            "avg training success": 0.4,
        },
        headers=headers,
    )
    assert pred.status_code == 200

    history = await client.get(f"/api/v1/athletes/{athlete_id}/predictions", headers=headers)
    assert history.status_code == 200
    assert len(history.json()) == 1
    assert history.json()[0]["risk_level"] in ("low", "medium", "high")
