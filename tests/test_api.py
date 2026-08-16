from fastapi.testclient import TestClient

from src.api.app import app


client = TestClient(app)


def test_healthcheck():
    response = client.get('/health')
    assert response.status_code == 200
    assert response.json()['status'] == 'ok'


def test_predict_injury():
    payload = {
        'total kms': 30,
        'avg recovery': 0.18,
        'avg exertion': 0.1,
        'max km one day': 15,
        'nr. sessions': 5,
        'nr. rest days': 2,
        'total km Z3-4': 10,
        'total km Z5-T1-T2': 0.5,
        'nr. strength trainings': 2,
        'avg training success': 0.1,
    }
    response = client.post('/predict', json=payload)
    assert response.status_code == 200
    body = response.json()
    assert 'injury_prediction' in body
    assert 'injury_probability' in body
    assert 'risk_level' in body
