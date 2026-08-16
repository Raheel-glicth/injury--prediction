from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / 'data' / 'raw'


def load_primary_dataset(path: str | Path | None = None) -> pd.DataFrame:
    """Load the weekly runner time-series dataset that contains the binary injury target."""
    if path is None:
        path = RAW_DIR / 'week_approach_maskedID_timeseries.csv'
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f'Dataset not found: {path}')
    df = pd.read_csv(path)
    return df


def summarize_dataset(df: pd.DataFrame) -> dict:
    summary = {
        'rows': int(df.shape[0]),
        'columns': int(df.shape[1]),
        'columns_list': list(df.columns),
        'dtypes': df.dtypes.astype(str).to_dict(),
        'missing_values': df.isna().sum().to_dict(),
        'duplicate_rows': int(df.duplicated().sum()),
        'injury_counts': df['injury'].value_counts(dropna=False).to_dict() if 'injury' in df.columns else {},
        'athlete_count': int(df['Athlete ID'].nunique()) if 'Athlete ID' in df.columns else None,
        'date_min': int(df['Date'].min()) if 'Date' in df.columns else None,
        'date_max': int(df['Date'].max()) if 'Date' in df.columns else None,
    }
    return summary


def save_json(data: dict, path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', encoding='utf-8') as handle:
        json.dump(data, handle, indent=2)
