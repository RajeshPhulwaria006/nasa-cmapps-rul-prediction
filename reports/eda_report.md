# FD001 Exploratory Data Analysis (Stage 2)

## Scope and reproducibility

- **Dataset:** NASA C-MAPSS FD001 processed CSVs.
- **Training table:** 20,631 rows; 100 engines.
- **Test table:** 13,096 rows; 100 engines.
- **Training cycles per engine:** minimum 128, maximum 362, mean 206.31.
- **RUL definition used for training EDA:** each engine's maximum observed training cycle minus the current cycle. The final observed training row for each engine therefore has RUL 0.
- **Figures:** saved under `reports/figures/` by `src/nasa_cmapps_rul_prediction/eda.py`.

This report describes the processed files available at run time. Re-run the script after changing the input data.

## Figures

1. `reports/figures/01_training_cycles_per_engine.png` — training trajectory length by engine.
2. `reports/figures/02_sensor_distributions.png` — distributions for all 21 sensors.
3. `reports/figures/03_selected_sensor_trajectories.png` — four selected sensors across multiple engines.
4. `reports/figures/04_sensor_rul_correlations.png` — Pearson correlation of sensors with derived training RUL.
5. `reports/figures/05_operating_settings_vs_rul.png` — operating settings against derived training RUL.

## Observations

### 1. Trajectory lengths differ across engines

Training trajectories range from **128 to 362 cycles** (mean **206.31**). Each row should therefore be interpreted as part of an engine-specific time series rather than an independent engine sample.

### 2. Constant and near-constant sensors

- **Constant in this training table (one unique value):** `sensor_1`, `sensor_5`, `sensor_10`, `sensor_16`, `sensor_18`, `sensor_19`.
- **Near-constant by the simple two-unique-value check:** `sensor_6`.

These are descriptive screening results, not an automatic feature-removal decision. Check the same behavior on validation data before deciding whether to remove any feature.

### 3. Sensor–RUL relationships

The strongest absolute Pearson correlations in this run are:

| Sensor | Pearson correlation with derived RUL |
|---|---:|
| `sensor_11` | -0.6962 |
| `sensor_4` | -0.6789 |
| `sensor_12` | 0.6720 |
| `sensor_7` | 0.6572 |
| `sensor_15` | -0.6427 |
| `sensor_21` | 0.6357 |
| `sensor_20` | 0.6294 |
| `sensor_2` | -0.6065 |

The sign indicates the direction of a linear association with the derived target. It does not establish causation, guarantee out-of-sample predictive value, or capture nonlinear and temporal relationships. Correlations are computed across rows, so rows from the same engine are repeated observations; they should not be treated as independent samples for inferential claims.

### 4. Operating settings

| Setting | Unique values | Standard deviation | Pearson correlation with RUL |
|---|---:|---:|---:|
| `setting_1` | 158 | 0.0022 | -0.0032 |
| `setting_2` | 13 | 0.0003 | -0.0019 |
| `setting_3` | 1 | 0.0000 | undefined (zero variance) |

FD001 is designed around a single operating-condition regime. The observed setting distributions should still be inspected because small variations may co-vary with sensor measurements. The scatter plots are exploratory and do not demonstrate that settings cause changes in RUL.

### 5. Time-series patterns

The trajectory figure plots selected sensor values against cycle for multiple engines. Comparing within-engine trajectories helps reveal whether a sensor drifts, remains stable, or varies differently between engines. A pooled distribution alone cannot show these temporal patterns.

## Limitations

- FD001 is simulated benchmark data; results do not by themselves establish performance on real engines.
- RUL labels for training rows are derived from the observed run-to-failure endpoints. This is appropriate for EDA but does not represent the unknown RUL for a truncated test row.
- Pearson correlation measures linear association and can miss nonlinear relationships.
- Row-level correlations mix within-engine and between-engine variation and are not causal evidence.
- Sensor variance or correlation alone is not enough to select features. Feature decisions belong in later, engine-level validation experiments.
- This EDA does not train a model, tune features, or use the official test labels for model selection.

## Stage 2 checkpoint

- [x] Plot training cycles per engine and sensor distributions.
- [x] Identify constant and near-constant sensors.
- [x] Plot selected sensors over time for multiple engines.
- [x] Inspect sensor–RUL correlations and operating-setting effects.
- [x] Save five figures and record observations and limitations.
