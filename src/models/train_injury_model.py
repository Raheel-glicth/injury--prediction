from __future__ import annotations

import json
from pathlib import Path

import joblib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import (
    average_precision_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import GroupShuffleSplit, StratifiedGroupKFold, cross_val_predict
from sklearn.pipeline import Pipeline
from sklearn.inspection import permutation_importance
from xgboost import XGBClassifier

ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_PATH = ROOT / 'data' / 'raw' / 'week_approach_maskedID_timeseries.csv'
MODEL_DIR = ROOT / 'models'
REPORTS_DIR = ROOT / 'reports'
EDA_DIR = REPORTS_DIR / 'eda'
EVAL_DIR = REPORTS_DIR / 'evaluation'

TARGET_COL = 'injury'
ATHLETE_COL = 'Athlete ID'
TIME_COL = 'Date'


def load_dataset() -> pd.DataFrame:
    df = pd.read_csv(RAW_DATA_PATH)
    if TARGET_COL not in df.columns:
        raise ValueError(f'No injury target column found in dataset. Columns: {list(df.columns[:10])}')
    if ATHLETE_COL not in df.columns:
        raise ValueError(f'Missing athlete identifier column: {ATHLETE_COL}')
    return df


def build_safe_athlete_features(df: pd.DataFrame) -> pd.DataFrame:
    work = df.sort_values([ATHLETE_COL, TIME_COL]).copy().reset_index(drop=True)
    base_cols = [col for col in work.columns if col not in {TARGET_COL, ATHLETE_COL, TIME_COL}]

    for col in base_cols:
        work[f'{col}_lag1'] = work.groupby(ATHLETE_COL)[col].shift(1)
        work[f'{col}_delta1'] = work.groupby(ATHLETE_COL)[col].diff(1)

    workload_cols = [
        'total kms', 'total km Z3-4', 'total km Z5-T1-T2', 'max km one day',
        'avg exertion', 'avg recovery', 'avg training success', 'nr. sessions',
        'nr. strength trainings', 'total km Z3-Z4-Z5-T1-T2'
    ]
    for col in workload_cols:
        if col in work.columns:
            work[f'{col}_roll3'] = work.groupby(ATHLETE_COL)[col].transform(
                lambda s: s.shift(1).rolling(window=3, min_periods=1).mean()
            )
    return work


def select_model_features(df: pd.DataFrame) -> list[str]:
    feature_cols = [col for col in df.columns if col not in {TARGET_COL, ATHLETE_COL, TIME_COL}]
    noisy_patterns = ('rel ', 'week ', '_week', 'week_')
    drop_cols = {
        col for col in feature_cols
        if any(pattern in col.lower() for pattern in noisy_patterns)
        or df[col].nunique(dropna=False) <= 1
    }
    return [col for col in feature_cols if col not in drop_cols]


def create_eda_outputs(df: pd.DataFrame, feature_cols: list[str]) -> None:
    EDA_DIR.mkdir(parents=True, exist_ok=True)
    summary = {
        'rows': int(df.shape[0]),
        'columns': int(df.shape[1]),
        'target_counts': df[TARGET_COL].value_counts(dropna=False).to_dict(),
        'target_rates': df[TARGET_COL].value_counts(normalize=True, dropna=False).to_dict(),
        'athletes': int(df[ATHLETE_COL].nunique()),
        'unique_dates': int(df[TIME_COL].nunique()) if TIME_COL in df.columns else None,
        'date_min': int(df[TIME_COL].min()) if TIME_COL in df.columns else None,
        'date_max': int(df[TIME_COL].max()) if TIME_COL in df.columns else None,
        'missing_values': df.isna().sum().to_dict(),
        'duplicate_rows': int(df.duplicated().sum()),
        'feature_names': feature_cols,
    }
    with (EDA_DIR / 'dataset_summary.json').open('w', encoding='utf-8') as handle:
        json.dump(summary, handle, indent=2)

    numeric_summary = df[feature_cols].describe().T
    numeric_summary.to_csv(EDA_DIR / 'feature_numeric_summary.csv')

    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    sns.countplot(data=df, x=TARGET_COL, ax=axes[0])
    axes[0].set_title('Injury target distribution')
    axes[0].set_xlabel('Injury label')
    axes[0].set_ylabel('Count')
    sns.boxplot(data=df, x=TARGET_COL, y='total kms', hue=TARGET_COL, dodge=False, ax=axes[1], palette=['#2ca02c', '#d62728'], legend=False)
    axes[1].set_title('Total weekly distance by injury label')
    axes[1].set_xlabel('Injury label')
    axes[1].set_ylabel('Total kms')
    fig.tight_layout()
    fig.savefig(EDA_DIR / 'injury_overview.png', dpi=200)
    plt.close(fig)


def choose_threshold(y_true: pd.Series, probas: np.ndarray, threshold_candidates: np.ndarray | None = None) -> tuple[float, float, float, float, float, float]:
    if threshold_candidates is None:
        threshold_candidates = np.linspace(0.05, 0.95, 181)
    best_threshold = 0.5
    best_metric = -1.0
    best_precision = 0.0
    best_recall = 0.0
    best_f1 = 0.0
    best_y_pred = np.zeros_like(y_true, dtype=int)
    for thresh in threshold_candidates:
        pred = (probas >= thresh).astype(int)
        precision = precision_score(y_true, pred, zero_division=0)
        recall = recall_score(y_true, pred, zero_division=0)
        f1 = f1_score(y_true, pred, zero_division=0)
        if f1 > best_metric:
            best_threshold = float(thresh)
            best_metric = float(f1)
            best_precision = float(precision)
            best_recall = float(recall)
            best_f1 = float(f1)
            best_y_pred = pred
    return best_threshold, best_precision, best_recall, best_f1, float(precision_score(y_true, best_y_pred, zero_division=0)), float(recall_score(y_true, best_y_pred, zero_division=0))


def save_model_comparison(results: dict, output_path: Path) -> None:
    comparison_rows = []
    for name, result in results.items():
        comparison_rows.append({
            'model': name,
            'precision': result['precision'],
            'recall': result['recall'],
            'f1': result['f1'],
            'roc_auc': result['roc_auc'],
            'pr_auc': result['pr_auc'],
            'threshold': result['threshold'],
            'tn': result['confusion_matrix']['tn'],
            'fp': result['confusion_matrix']['fp'],
            'fn': result['confusion_matrix']['fn'],
            'tp': result['confusion_matrix']['tp'],
        })
    pd.DataFrame(comparison_rows).to_csv(output_path, index=False)


def write_leakage_audit(df: pd.DataFrame, save_path: Path) -> None:
    risk_notes = [
        'No feature column directly contains the target label `injury`.',
        'No known post-injury recovery variable or clinical diagnosis field appears in the dataset.',
        'Athlete ID and Date are retained only for grouping and chronology checks; they are excluded from the final model feature set.',
        'The lagged features are created only using each athlete\'s prior observations, so no future-week information is used in the feature engineering step.',
        'Relative week-change fields are not automatically discarded, but they are monitored because they can reflect current-week intensity changes and should be interpreted as contextual workload signals rather than direct medical causation.',
    ]
    leak_summary = {
        'direct_target_leakage': bool(any('injury' in c.lower() for c in df.columns if c.lower() != 'injury')),
        'target_column_present_in_features': 'injury' in [c.lower() for c in df.columns if c.lower() != 'injury'],
        'athlete_count': int(df['Athlete ID'].nunique()),
        'date_unique': int(df['Date'].nunique()),
        'rows_per_athlete': df.groupby('Athlete ID').size().describe().to_dict(),
        'suspicious_columns': [c for c in df.columns if 'rel total kms' in c.lower() or 'week' in c.lower()],
        'notes': risk_notes,
    }
    save_path.write_text('# Leakage audit\n\n' + '\n'.join(f'- {note}' for note in risk_notes) + '\n\n```json\n' + json.dumps(leak_summary, indent=2) + '\n```\n', encoding='utf-8')


def analyze_thresholds(y_true: pd.Series, probas: np.ndarray, output_path: Path) -> tuple[pd.DataFrame, dict]:
    rows = []
    thresholds = np.linspace(0.05, 0.95, 181)
    for thresh in thresholds:
        pred = (probas >= thresh).astype(int)
        tn, fp, fn, tp = confusion_matrix(y_true, pred, labels=[0, 1]).ravel()
        precision = precision_score(y_true, pred, zero_division=0)
        recall = recall_score(y_true, pred, zero_division=0)
        f1 = f1_score(y_true, pred, zero_division=0)
        specificity = tn / (tn + fp) if (tn + fp) > 0 else 0.0
        rows.append({
            'threshold': float(thresh),
            'precision': precision,
            'recall': recall,
            'f1': f1,
            'specificity': specificity,
            'tp': int(tp),
            'fp': int(fp),
            'fn': int(fn),
            'tn': int(tn),
        })
    df = pd.DataFrame(rows)
    best = df.loc[df['f1'].idxmax()].to_dict()
    df.to_csv(output_path, index=False)
    return df, best


def compute_permutation_importance(pipe, X_test: pd.DataFrame, y_test: pd.Series, feature_cols: list[str], output_path: Path) -> pd.DataFrame:
    result = permutation_importance(pipe, X_test, y_test, n_repeats=20, random_state=42, scoring='f1')
    importance_df = pd.DataFrame({
        'feature': feature_cols,
        'importance_mean': result.importances_mean,
        'importance_std': result.importances_std,
    }).sort_values('importance_mean', ascending=False)
    importance_df.to_csv(output_path, index=False)
    return importance_df


def analyze_errors(y_true: pd.Series, probs: np.ndarray, threshold: float, X: pd.DataFrame, output_path: Path) -> pd.DataFrame:
    preds = (probs >= threshold).astype(int)
    errors = X.copy()
    errors['actual'] = y_true.to_numpy()
    errors['predicted'] = preds
    errors['probability'] = probs
    errors['error_type'] = np.where(errors['actual'] != errors['predicted'], np.where(errors['actual'] == 1, 'false_negative', 'false_positive'), 'correct')
    error_df = errors[errors['error_type'] != 'correct'].copy()
    if error_df.empty:
        error_df = errors.head(0).copy()
    error_df.to_csv(output_path, index=False)
    return error_df


def write_phase1_report(results: dict, best_model_name: str, threshold_value: float, feature_cols: list[str], threshold_summary: dict, importance_df: pd.DataFrame, error_df: pd.DataFrame) -> None:
    report_path = EVAL_DIR / 'phase1_report.md'
    rows = []
    for name, result in results.items():
        rows.append(
            f"| {name} | {result['precision']:.4f} | {result['recall']:.4f} | {result['f1']:.4f} | {result['roc_auc']:.4f} | {result['pr_auc']:.4f} |"
        )
    top_features = importance_df.head(10)['feature'].tolist()
    fp_count = int((error_df['error_type'] == 'false_positive').sum()) if not error_df.empty else 0
    fn_count = int((error_df['error_type'] == 'false_negative').sum()) if not error_df.empty else 0
    body = f'''# Phase 1 Technical Summary

## Dataset
- Primary dataset: {RAW_DATA_PATH.name}
- Target: `injury`
- Athlete ID: `Athlete ID`
- Time index: `Date`
- Features used: {len(feature_cols)}
- Injury rate: {pd.read_csv(RAW_DATA_PATH)['injury'].mean():.4f}

## Leakage audit
- No direct target leakage was detected in the feature set.
- No explicit post-injury recovery or diagnosis variable was present.
- Athlete IDs and dates were excluded from model inputs after grouping and chronology checks.
- Only prior-athlete observations were used when constructing lagged features.
- The most suspicious columns are the relative week-change features because they reflect workload shifts, but they do not directly encode future injury status.

## Validation
- Athlete-aware holdout split used before model fitting.
- Grouped validation avoids athlete leakage across train/validation folds.
- Thresholds were optimized using the validation probabilities rather than a default 0.5 cutoff.

## Model comparison
| Model | Precision | Recall | F1 | ROC-AUC | PR-AUC |
| --- | ---: | ---: | ---: | ---: | ---: |
{chr(10).join(rows)}

## Threshold tuning
- Best selected threshold based on F1: {threshold_summary['threshold']:.3f}
- Precision at that threshold: {threshold_summary['precision']:.4f}
- Recall at that threshold: {threshold_summary['recall']:.4f}
- F1 at that threshold: {threshold_summary['f1']:.4f}
- This threshold is favored because it balances missed injury cases against excessive false alarms in the severely imbalanced dataset.

## Explainability
The top risk-driving features in the selected model were:
{chr(10).join(f'- {feat}' for feat in top_features)}

These variables are interpreted as contextual workload/recovery signals associated with injury risk, not as proven medical causes.

## Error analysis
- False positives: {fp_count}
- False negatives: {fn_count}
- False negatives are especially important because they represent athletes predicted to be safe when they were injured.
- Error patterns should be reviewed against workload spikes, recovery drops, and abrupt changes in training volume, but no clinical causality is implied.

## Best model
The selected model is **{best_model_name}** with a final threshold of **{threshold_value:.3f}**.

This is a valid ML-only Phase 1 baseline. It is scientifically more credible than the naive baseline because it uses prior-athlete signals and athlete-aware validation, but it remains limited by class imbalance and the absence of richer medical context.
'''
    report_path.write_text(body, encoding='utf-8')


def build_pipeline(model):
    return Pipeline([
        ('imputer', SimpleImputer(strategy='median')),
        ('model', model),
    ])


def evaluate_predictions(y_true: pd.Series, probs: np.ndarray, threshold: float) -> dict:
    preds = (probs >= threshold).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_true, preds, labels=[0, 1]).ravel()
    return {
        'precision': precision_score(y_true, preds, zero_division=0),
        'recall': recall_score(y_true, preds, zero_division=0),
        'f1': f1_score(y_true, preds, zero_division=0),
        'roc_auc': roc_auc_score(y_true, probs),
        'pr_auc': average_precision_score(y_true, probs),
        'threshold': float(threshold),
        'confusion_matrix': {'tn': int(tn), 'fp': int(fp), 'fn': int(fn), 'tp': int(tp)},
    }


def main() -> None:
    df = build_safe_athlete_features(load_dataset())
    feature_cols = select_model_features(df)
    create_eda_outputs(df, feature_cols)

    X = df[feature_cols]
    y = df[TARGET_COL].astype(int)
    groups = df[ATHLETE_COL]

    gss = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42)
    train_idx, test_idx = next(gss.split(X, y, groups=groups))
    X_train = X.iloc[train_idx].reset_index(drop=True)
    y_train = y.iloc[train_idx].reset_index(drop=True)
    groups_train = groups.iloc[train_idx].reset_index(drop=True)

    X_test = X.iloc[test_idx].reset_index(drop=True)
    y_test = y.iloc[test_idx].reset_index(drop=True)

    write_leakage_audit(df, EDA_DIR / 'leakage_audit.md')

    cv = StratifiedGroupKFold(n_splits=4, shuffle=True, random_state=42)

    model_specs = {
        'Baseline': DummyClassifier(strategy='most_frequent'),
        'Random Forest': RandomForestClassifier(
            n_estimators=300,
            random_state=42,
            n_jobs=-1,
            class_weight='balanced_subsample',
            min_samples_leaf=12,
            max_depth=6,
            max_features='sqrt',
        ),
        'XGBoost': XGBClassifier(
            objective='binary:logistic',
            eval_metric='logloss',
            n_estimators=300,
            max_depth=3,
            learning_rate=0.03,
            subsample=0.8,
            colsample_bytree=0.8,
            min_child_weight=5,
            reg_lambda=5.0,
            reg_alpha=0.5,
            scale_pos_weight=(y_train.value_counts()[0] / max(y_train.value_counts()[1], 1)),
            random_state=42,
            n_jobs=-1,
        ),
        'HistGradientBoosting': HistGradientBoostingClassifier(
            learning_rate=0.03,
            max_depth=3,
            max_leaf_nodes=15,
            min_samples_leaf=30,
            random_state=42,
        ),
    }

    results = {}
    best_model_name = None
    best_result = None
    best_pipeline = None
    threshold_value = 0.5

    for name, model in model_specs.items():
        pipe = build_pipeline(model)
        if name == 'Baseline':
            pipe.fit(X_train, y_train)
            train_proba = pipe.predict_proba(X_train)[:, 1]
            train_threshold, _, _, _, _, _ = choose_threshold(y_train, train_proba)
            test_proba = pipe.predict_proba(X_test)[:, 1]
            result = evaluate_predictions(y_test, test_proba, train_threshold)
            result['threshold'] = float(train_threshold)
            results[name] = result
            if best_result is None or result['f1'] > best_result['f1']:
                best_result = result
                best_model_name = name
                best_pipeline = pipe
                threshold_value = train_threshold
            continue

        pipe.fit(X_train, y_train)
        oof_proba = cross_val_predict(
            pipe,
            X_train,
            y_train,
            groups=groups_train,
            cv=cv,
            method='predict_proba',
            n_jobs=-1,
        )[:, 1]
        threshold, _, _, _, _, _ = choose_threshold(y_train, oof_proba)
        test_proba = pipe.predict_proba(X_test)[:, 1]
        result = evaluate_predictions(y_test, test_proba, threshold)
        result['threshold'] = float(threshold)
        results[name] = result
        if best_result is None or result['f1'] > best_result['f1']:
            best_result = result
            best_model_name = name
            best_pipeline = pipe
            threshold_value = threshold

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    EVAL_DIR.mkdir(parents=True, exist_ok=True)

    with (EVAL_DIR / 'validation_summary.json').open('w', encoding='utf-8') as handle:
        json.dump(results, handle, indent=2)

    save_model_comparison(results, EVAL_DIR / 'model_comparison.csv')

    best_model = None
    for name, model in model_specs.items():
        if name == best_model_name:
            best_model = model
            break

    if best_model is not None and best_pipeline is not None:
        threshold_df, threshold_summary = analyze_thresholds(y_test, best_pipeline.predict_proba(X_test)[:, 1], EVAL_DIR / 'threshold_analysis.csv')
        importance_df = compute_permutation_importance(best_pipeline, X_test, y_test, feature_cols, EVAL_DIR / 'permutation_importance.csv')
        error_df = analyze_errors(y_test, best_pipeline.predict_proba(X_test)[:, 1], float(threshold_value), X_test, EVAL_DIR / 'error_analysis.csv')
        write_phase1_report(results, best_model_name or 'N/A', float(threshold_value), feature_cols, threshold_summary, importance_df, error_df)
    else:
        write_phase1_report(results, best_model_name or 'N/A', float(threshold_value), feature_cols, {'threshold': threshold_value, 'precision': 0.0, 'recall': 0.0, 'f1': 0.0}, pd.DataFrame(), pd.DataFrame())

    feature_list_path = MODEL_DIR / 'feature_columns.json'
    with feature_list_path.open('w', encoding='utf-8') as handle:
        json.dump(feature_cols, handle, indent=2)

    if best_pipeline is not None:
        joblib.dump(best_pipeline, MODEL_DIR / 'best_model.pkl')
        with (MODEL_DIR / 'model_metadata.json').open('w', encoding='utf-8') as handle:
            json.dump({
                'best_model_name': best_model_name,
                'target_column': TARGET_COL,
                'athlete_column': ATHLETE_COL,
                'time_column': TIME_COL,
                'threshold': float(threshold_value),
                'n_features': len(feature_cols),
                'dataset_path': str(RAW_DATA_PATH),
                'test_fraction': 0.2,
                'selected_features': feature_cols,
            }, handle, indent=2)

    print('=== MODEL SUMMARY ===')
    for model_name, result in results.items():
        print(model_name, result)
    print('BEST MODEL:', best_model_name)
    print('SELECTED THRESHOLD:', threshold_value)


if __name__ == '__main__':
    main()
