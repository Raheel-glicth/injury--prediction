# Phase 1 Technical Summary

## Dataset
- Primary dataset: week_approach_maskedID_timeseries.csv
- Target: `injury`
- Athlete ID: `Athlete ID`
- Time index: `Date`
- Features used: 208
- Injury rate: 0.0134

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
| Baseline | 0.0000 | 0.0000 | 0.0000 | 0.5000 | 0.0119 |
| Random Forest | 0.5600 | 0.9459 | 0.7035 | 0.9831 | 0.6526 |
| XGBoost | 0.5620 | 0.9189 | 0.6974 | 0.9959 | 0.6527 |
| HistGradientBoosting | 0.5726 | 0.9595 | 0.7172 | 0.9831 | 0.6456 |

## Threshold tuning
- Best selected threshold based on F1: 0.050
- Precision at that threshold: 0.5726
- Recall at that threshold: 0.9595
- F1 at that threshold: 0.7172
- This threshold is favored because it balances missed injury cases against excessive false alarms in the severely imbalanced dataset.

## Explainability
The top risk-driving features in the selected model were:
- max km one day.2_delta1
- max km one day.1_delta1
- max exertion_delta1
- nr. rest days_delta1
- max km one day_delta1
- max exertion.1_delta1
- min recovery.1_delta1
- nr. days with interval session.2_delta1
- nr. rest days.2_delta1
- min exertion_delta1

These variables are interpreted as contextual workload/recovery signals associated with injury risk, not as proven medical causes.

## Error analysis
- False positives: 53
- False negatives: 3
- False negatives are especially important because they represent athletes predicted to be safe when they were injured.
- Error patterns should be reviewed against workload spikes, recovery drops, and abrupt changes in training volume, but no clinical causality is implied.

## Best model
The selected model is **HistGradientBoosting** with a final threshold of **0.050**.

This is a valid ML-only Phase 1 baseline. It is scientifically more credible than the naive baseline because it uses prior-athlete signals and athlete-aware validation, but it remains limited by class imbalance and the absence of richer medical context.
