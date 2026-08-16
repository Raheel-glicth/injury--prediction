from __future__ import annotations

from typing import Any

from fastapi import FastAPI
from pydantic import AliasChoices, BaseModel, ConfigDict, Field

from src.models.predictor import predict_injury


class InjuryRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    total_kms: float = Field(..., validation_alias=AliasChoices('total kms', 'total_kms'))
    avg_recovery: float = Field(..., validation_alias=AliasChoices('avg recovery', 'avg_recovery'))
    avg_exertion: float = Field(..., validation_alias=AliasChoices('avg exertion', 'avg_exertion'))
    max_km_one_day: float = Field(..., validation_alias=AliasChoices('max km one day', 'max_km_one_day'))
    nr_sessions: float = Field(..., validation_alias=AliasChoices('nr. sessions', 'nr_sessions'))
    nr_rest_days: float = Field(..., validation_alias=AliasChoices('nr. rest days', 'nr_rest_days'))
    total_km_Z3_4: float = Field(..., validation_alias=AliasChoices('total km Z3-4', 'total_km_Z3_4'))
    total_km_Z5_T1_T2: float = Field(..., validation_alias=AliasChoices('total km Z5-T1-T2', 'total_km_Z5_T1_T2'))
    nr_strength_trainings: float = Field(..., validation_alias=AliasChoices('nr. strength trainings', 'nr_strength_trainings'))
    avg_training_success: float = Field(..., validation_alias=AliasChoices('avg training success', 'avg_training_success'))

    def as_feature_dict(self) -> dict[str, Any]:
        return {
            'total kms': self.total_kms,
            'avg recovery': self.avg_recovery,
            'avg exertion': self.avg_exertion,
            'max km one day': self.max_km_one_day,
            'nr. sessions': self.nr_sessions,
            'nr. rest days': self.nr_rest_days,
            'total km Z3-4': self.total_km_Z3_4,
            'total km Z5-T1-T2': self.total_km_Z5_T1_T2,
            'nr. strength trainings': self.nr_strength_trainings,
            'avg training success': self.avg_training_success,
        }


app = FastAPI(title='Injury prediction API', version='0.1.0')


@app.get('/health')
def healthcheck() -> dict[str, str]:
    return {'status': 'ok'}


@app.post('/predict')
def predict(payload: InjuryRequest) -> dict[str, Any]:
    return predict_injury(payload.as_feature_dict())


if __name__ == '__main__':
    import uvicorn

    uvicorn.run('src.api.app:app', host='0.0.0.0', port=8000, reload=False)
