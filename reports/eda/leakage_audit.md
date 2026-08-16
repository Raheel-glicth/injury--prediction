# Leakage audit

- No feature column directly contains the target label `injury`.
- No known post-injury recovery variable or clinical diagnosis field appears in the dataset.
- Athlete ID and Date are retained only for grouping and chronology checks; they are excluded from the final model feature set.
- The lagged features are created only using each athlete's prior observations, so no future-week information is used in the feature engineering step.
- Relative week-change fields are not automatically discarded, but they are monitored because they can reflect current-week intensity changes and should be interpreted as contextual workload signals rather than direct medical causation.

```json
{
  "direct_target_leakage": false,
  "target_column_present_in_features": false,
  "athlete_count": 74,
  "date_unique": 2614,
  "rows_per_athlete": {
    "count": 74.0,
    "mean": 578.3513513513514,
    "std": 426.8664874979456,
    "min": 43.0,
    "25%": 269.0,
    "50%": 426.5,
    "75%": 753.0,
    "max": 1791.0
  },
  "suspicious_columns": [
    "rel total kms week 0_1",
    "rel total kms week 0_2",
    "rel total kms week 1_2",
    "rel total kms week 0_1_lag1",
    "rel total kms week 0_1_delta1",
    "rel total kms week 0_2_lag1",
    "rel total kms week 0_2_delta1",
    "rel total kms week 1_2_lag1",
    "rel total kms week 1_2_delta1"
  ],
  "notes": [
    "No feature column directly contains the target label `injury`.",
    "No known post-injury recovery variable or clinical diagnosis field appears in the dataset.",
    "Athlete ID and Date are retained only for grouping and chronology checks; they are excluded from the final model feature set.",
    "The lagged features are created only using each athlete's prior observations, so no future-week information is used in the feature engineering step.",
    "Relative week-change fields are not automatically discarded, but they are monitored because they can reflect current-week intensity changes and should be interpreted as contextual workload signals rather than direct medical causation."
  ]
}
```
