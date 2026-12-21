# NASA C-MAPSS: Remaining Useful Life Prediction

Predict the **Remaining Useful Life (RUL)** of turbofan engines using NASA's C-MAPSS simulated sensor data and machine learning.

## Overview

Engine degradation can be monitored through sensor measurements over multiple operating cycles. This project aims to estimate how many cycles an engine can operate before reaching its end-of-life condition.

**Goal:** Build a reproducible ML pipeline for predictive maintenance, starting with the FD001 dataset.

## Dataset

- **Source:** NASA C-MAPSS turbofan engine degradation benchmark
- **Training data:** Sensor measurements with run-to-failure trajectories
- **Test data:** Partial engine trajectories
- **Features:** 3 operational settings and 21 sensor measurements
- **Target:** Remaining Useful Life (number of cycles)

The dataset contains four subsets: FD001, FD002, FD003, and FD004, with different operating conditions and fault modes.

## Methodology

1. **Data exploration:** Inspect engine trajectories, sensor distributions, and degradation patterns.
2. **Target engineering:** Calculate RUL labels from each engine's operating cycles.
3. **Baseline modeling:** Establish a simple baseline and train regression models.
4. **Feature experiments:** Evaluate RUL capping, sensor selection, and rolling-window features.
5. **Evaluation:** Measure MAE and RMSE using engine-level validation splits.
6. **Deployment:** Extend the selected model into an API and an interactive dashboard.

## Tech Stack

- Python, NumPy, Pandas
- Matplotlib, Seaborn
- Scikit-learn
- PyTorch (planned for sequence modeling)
- FastAPI and Streamlit (planned for deployment)

## Project Structure

```text
nasa-cmapss-rul-prediction/
├── docs
│   └── trajectory.md
├── models/...
├── notebooks/...
├── src
│   ├── data/...
│   └── nasa_cmapps_rul_prediction/...
├── tests
├── .gitignore
├── LICENSE
├── README.md
└── pyproject.toml
```

## Evaluation

- **MAE:** Average absolute prediction error in cycles.
- **RMSE:** Penalizes larger prediction errors more heavily.
- **Validation strategy:** Split by engine to reduce data leakage between training and validation.

## Limitations

C-MAPSS is a simulated benchmark. Strong benchmark performance does not guarantee reliable predictions on real-world engines.

## References

- [NASA Prognostics Center of Excellence](https://www.nasa.gov/intelligent-systems-division/)
- [NASA C-MAPSS Dataset](https://data.nasa.gov/)

---

# Data Audit — integration notes

The script reads the current repository's `src/data/` layout, including `src/data/CMAPSSData.zip`, and writes `docs/data_audit.md`. It uses only the Python standard library.

Run from the repository root after copying the files:

```bash
uv run python -m nasa_cmapps_rul_prediction.data_audit
```

Or use the configured console script:

```bash
uv run nasa-cmapps-rul-prediction
```

A non-zero exit code means at least one check failed or a required file could not be found. The Markdown report is still written so the failure can be inspected. This package was syntax-checked only in this workspace; the dataset audit has not been run against your repository's data.


**Status:** In development. Initial experiments begin with FD001 before expanding to the remaining subsets.
