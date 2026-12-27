# NASA C-MAPSS Remaining Useful Life (RUL) Prediction

A reproducible machine learning study for estimating the remaining useful life of simulated turbofan engines using NASA's C-MAPSS degradation dataset.

The project investigates sensor degradation, establishes regression baselines, and tests whether controlled feature engineering improves RUL predictions.

## Project Overview

Predictive maintenance estimates how much operating life remains before equipment reaches failure. In this project, sensor readings collected over engine operating cycles are used to estimate Remaining Useful Life (RUL), measured in cycles.

**Current focus:** FD001 — a single operating condition with a single fault mode.

The project follows an incremental workflow:

1. Data auditing and validation
2. Exploratory data analysis (EDA)
3. Sensor–RUL relationship analysis
4. Baseline regression models
5. Controlled feature experiments
6. Further validation and evaluation on the official test set

## Dataset

The NASA C-MAPSS benchmark contains simulated turbofan engine trajectories with three operational settings and 21 sensor measurements.

| Property | FD001 |
|---|---|
| Training engines | 100 |
| Training observations | 20,631 |
| Raw columns | 26 |
| Operational settings | 3 |
| Sensor measurements | 21 |
| Target | Remaining Useful Life (cycles) |

For each training engine, the uncapped RUL target is calculated as:

\[
RUL_{i,t}=T_i-t
\]

where \(T_i\) is the engine's final observed training cycle and \(t\) is the current cycle.

The dataset also provides partially observed test trajectories and reference RUL labels for evaluation. These official test labels should remain separate from model selection and feature experimentation.

The benchmark contains four subsets: FD001, FD002, FD003, and FD004. This study begins with FD001 before extending the methodology to the other subsets.

## Exploratory Data Analysis

The EDA examined engine lifetimes, sensor variability, sensor trajectories, and relationships between sensor measurements and RUL.

### Sensor–RUL correlations

![FD001 sensor correlations with RUL](reports/figures/04_sensor_rul_correlations.png)

*Figure 1. Sensor–RUL correlations from the FD001 exploratory analysis.*

The strongest absolute Pearson correlations observed in FD001 included:

| Sensor | Pearson correlation |
|---|---:|
| `sensor_11` | -0.696 |
| `sensor_4` | -0.679 |
| `sensor_12` | +0.672 |
| `sensor_7` | +0.657 |
| `sensor_15` | -0.643 |
| `sensor_21` | +0.636 |
| `sensor_20` | +0.629 |
| `sensor_2` | -0.606 |
| `sensor_17` | -0.606 |
| `sensor_3` | -0.585 |

These results helped identify candidate sensors for subsequent experiments. Correlation alone does not establish causality or guarantee better predictive performance.

Additional analysis identified sensors with no variation in the analyzed FD001 training data. Such features provide no information to a model in that dataset and can be considered during preprocessing.

Detailed reports:

- [EDA Report](reports/eda_report2.md)
- [Sensor–RUL Case Study](reports/sensor_RUL_case-study.md)
- [Data Audit](reports/data_audit.md)

## Baseline Models

The initial baseline study compared Linear Regression against Random Forest using a validation split designed to hold out entire engines.

| Model | MAE (cycles) | RMSE (cycles) | R² |
|---|---:|---:|---:|
| Random Forest | **29.076** | **39.188** | **0.644** |
| Linear Regression | 31.285 | 39.687 | 0.635 |

Random Forest produced lower MAE and RMSE and a slightly higher R² than Linear Regression under this baseline evaluation protocol.

The baseline outputs are stored in `models/baseline_model_results/`:

- `results.csv` — model comparison metrics
- `actual_vs_preds-RF.png` — Random Forest prediction comparison
- `baseline_RF.pkl` — serialized baseline Random Forest model

These baseline results provide an initial reference for the feature-engineering study. They should not be compared directly with Stage 5 scores because the evaluation protocols differ.

## Stage 5 — Controlled Feature Experiments

The objective of Stage 5 was to test whether alternative target definitions and sensor representations improve RUL estimation.

All six configurations used `RandomForestRegressor` with:

- `n_estimators=200`
- `min_samples_leaf=2`
- `random_state=42`
- `n_jobs=-1`

The Stage 5 validation split held out 20 of the 100 engines. Five cut-off points were evaluated for each held-out engine, where the engine lifetime allowed it, resulting in 100 validation examples.

### Experiment results

| Experiment | Configuration | Features | MAE (cycles) | RMSE (cycles) |
|---|---|---:|---:|---:|
| E00 | Original features, uncapped RUL | 24 | 23.600 | 32.245 |
| E01 | Original features, RUL capped at 125 | 24 | **14.711** | **19.132** |
| E02 | Rolling means, window 10 | 45 | 21.341 | 32.456 |
| E03 | Rolling means + standard deviations, window 10 | 66 | 19.058 | 28.147 |
| E04 | Recent sensor changes (deltas) | 45 | 23.190 | 31.603 |
| E05 | Ten selected sensors + operating settings | 13 | 29.230 | 37.677 |

The complete experiment log is available at [`reports/experiments/results.csv`](reports/experiments/results.csv).

### What the experiments indicate

**1. Target capping changed the prediction results.**

Capping the training target at 125 produced the lowest reported MAE and RMSE. However, the validation cut-offs only covered actual RUL values of 20, 40, 60, 80, and 100 cycles. All are below the cap, so the capped and uncapped validation targets were identical for these examples.

This result is promising, but it does not establish that target capping improves predictions across the full RUL range. Additional validation examples with RUL above 125 are needed.

**2. Rolling statistics improved the uncapped-target baseline.**

E03, which added rolling means and standard deviations over ten cycles, reduced MAE from 23.600 to 19.058 cycles and RMSE from 32.245 to 28.147 cycles relative to E00.

This suggests that recent sensor levels and variability may provide useful predictive information. The improvement should be tested across a broader validation protocol before drawing a final conclusion.

**3. Sensor deltas provided only a small improvement.**

E04 achieved an MAE of 23.190 cycles, slightly below the baseline MAE of 23.600. The observed improvement was small and did not match the rolling-statistics result.

**4. Reducing the sensor set hurt performance.**

E05 achieved an MAE of 29.230 cycles and an RMSE of 37.677 cycles. Selecting sensors by absolute Pearson correlation alone removed information that was useful to the model, or otherwise produced a less effective representation.

This demonstrates why sensor selection should be assessed through predictive validation rather than correlation rankings alone.

### Prediction behavior and error analysis

![Controlled experiments: predicted versus actual RUL and prediction error distribution](reports/figures/pred_vs_actual-controlled_experiments.png)

*Figure 2. E03 prediction diagnostics: predicted versus actual RUL and the distribution of prediction errors.*

The prediction diagnostics show that the model captures the general relationship between RUL and sensor data, but some predictions substantially overestimate remaining useful life.

Prediction error is defined as:

**Prediction Error (e) = Predicted RUL − Actual RUL**

- Positive error indicates RUL overestimation.
- Negative error indicates RUL underestimation.
- Error near zero indicates a more accurate prediction.

Large positive errors are particularly relevant to predictive maintenance because an overestimated RUL could delay necessary maintenance.

The current diagnostic plot uses five fixed RUL cut-offs. The vertical bands in the scatter plot therefore reflect the validation design, while the error distribution highlights the need to investigate performance by RUL level and engine.

### Evaluation limitations

The Stage 5 results are preliminary and should be interpreted in the context of their validation design:

- Validation examples use fixed offsets of 20, 40, 60, 80, and 100 cycles before observed failure.
- Multiple cut-off examples from the same engine are related observations, not independent engine trajectories.
- The current evaluation does not adequately cover RUL values above 100 cycles.
- The capped-target experiment has not yet been evaluated across the full RUL range.
- The baseline and Stage 5 scores use different validation protocols and are not directly comparable.
- The experiment log records MAE and RMSE against the uncapped validation target. Its capped-target metric columns are identical because all validation targets are below 125.

The current results identify configurations worth investigating; they do not establish final benchmark performance.

## Repository Structure

```text
nasa-cmapps-rul-prediction/
├── docs/
│   └── trajectory.md
├── models/
│   └── baseline_model_results/
│       ├── actual_vs_preds-RF.png
│       ├── baseline_RF.pkl
│       └── results.csv
├── notebooks/
│   ├── analysis_fd001.ipynb
│   ├── train-validation.ipynb
│   └── features_experiments.ipynb
├── reports/
│   ├── data_audit.md
│   ├── eda_report.md
│   ├── eda_report2.md
│   ├── sensor_RUL_case-study.md
│   ├── experiments/
│   │   └── results.csv
│   └── figures/
│       ├── 01_training_cycles_per_engine.png
│       ├── 02_sensor_distributions.png
│       ├── 03_selected_sensor_trajectories.png
│       ├── 04_sensor_rul_correlations.png
│       └── pred_vs_actual-controlled_experiments.png
├── src/
│   └── data/
└── README.md
```

## Technology Stack

- **Python** — experiment implementation
- **Pandas and NumPy** — data preparation and feature engineering
- **Matplotlib and Seaborn** — visual analysis
- **Scikit-learn** — regression models and evaluation metrics
- **Jupyter Notebook** — reproducible analysis

## Reproducing the Experiments

Clone the repository:

```bash
git clone https://github.com/RajeshPhulwaria006/nasa-cmapps-rul-prediction.git
cd nasa-cmapps-rul-prediction
```

Install the project dependencies using the repository's configured environment:

```bash
uv sync
```

Open the relevant notebooks:

- [FD001 analysis](notebooks/analysis_fd001.ipynb)
- [Baseline training and validation](notebooks/train-validation.ipynb)
- [Controlled feature experiments](notebooks/features_experiments.ipynb)

The Stage 5 notebook writes its experiment metrics to `reports/experiments/results.csv` and saves its prediction diagnostic figure to `reports/figures/pred_vs_actual-controlled_experiments.png`.

Run the notebook cells in order to reproduce the analysis. The serialized baseline model is a saved artifact; it is separate from the six Stage 5 experiment configurations.

## Next Steps

- Expand validation to cover a wider range of actual RUL values.
- Evaluate errors by engine and RUL level.
- Reassess capped versus uncapped targets under a consistent evaluation protocol.
- Verify the rolling-statistics improvement across different validation cut-offs.
- Evaluate the selected configuration on the official FD001 test set using the reference RUL labels.
- Extend the methodology to FD002, FD003, and FD004.
- Consider a prediction API and dashboard after establishing a reliable evaluation pipeline.

## References

- [NASA Prognostics Center of Excellence](https://www.nasa.gov/intelligent-systems-division/)
- [NASA C-MAPSS benchmark information](https://data.nasa.gov/)

---

**Project status:** In development. FD001 data auditing, exploratory analysis, baseline regression, and initial controlled feature experiments have been completed. Broader validation and official test-set evaluation remain important next steps.
