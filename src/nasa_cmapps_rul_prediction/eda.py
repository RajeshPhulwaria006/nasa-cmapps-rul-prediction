"""Stage 2 exploratory data analysis for NASA C-MAPSS FD001.

Run from the repository root:
    uv run python src/nasa_cmapps_rul_prediction/eda.py

Reads:
    src/data/processed/train_FD001.csv
    src/data/processed/test_FD001.csv

Writes:
    reports/figures/*.png
    docs/eda_report.md
"""
from pathlib import Path
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "src" / "data" / "processed"
FIGURE_DIR = ROOT / "reports" / "figures"
REPORT_PATH = ROOT / "reports" / "eda_report.md"

ID_COL = "engine_id"
CYCLE_COL = "cycle"
SETTING_COLS = ["setting_1", "setting_2", "setting_3"]
SENSOR_COLS = [f"sensor_{i}" for i in range(1, 22)]


def load_data():
    train_path = DATA_DIR / "train_FD001.csv"
    test_path = DATA_DIR / "test_FD001.csv"
    if not train_path.exists() or not test_path.exists():
        raise FileNotFoundError(
            "Expected processed FD001 CSVs at "
            f"{train_path} and {test_path}. Check the Stage 1 data paths."
        )
    train = pd.read_csv(train_path)
    test = pd.read_csv(test_path)
    required = {ID_COL, CYCLE_COL, *SETTING_COLS, *SENSOR_COLS}
    for label, frame in (("train", train), ("test", test)):
        missing = sorted(required - set(frame.columns))
        if missing:
            raise ValueError(f"{label} CSV is missing required columns: {missing}")
    return train, test


def save_cycle_counts(train):
    counts = train.groupby(ID_COL)[CYCLE_COL].max().sort_index()
    fig, ax = plt.subplots(figsize=(12, 4.8))
    ax.bar(counts.index, counts.values, width=0.85)
    ax.set(title="FD001 training trajectory length by engine",
           xlabel="Engine ID", ylabel="Observed cycles")
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(FIGURE_DIR / "01_training_cycles_per_engine.png", dpi=160)
    plt.close(fig)
    return counts


def save_sensor_distributions(train):
    fig, axes = plt.subplots(7, 3, figsize=(13, 19))
    for i, sensor in enumerate(SENSOR_COLS):
        ax = axes.flat[i]
        ax.hist(train[sensor].dropna(), bins=35, edgecolor="white", linewidth=0.25)
        ax.set_title(sensor, fontsize=9)
        ax.tick_params(labelsize=7)
    fig.suptitle("FD001 training sensor distributions", y=1.002)
    fig.tight_layout()
    fig.savefig(FIGURE_DIR / "02_sensor_distributions.png", dpi=160,
                bbox_inches="tight")
    plt.close(fig)


def save_sensor_trajectories(train):
    # Fixed engine IDs make the plot reproducible; only IDs present in data are used.
    candidates = [1, 20, 40, 60, 80, 100]
    engine_ids = [e for e in candidates if e in set(train[ID_COL])]
    selected = ["sensor_2", "sensor_4", "sensor_11", "sensor_12"]
    fig, axes = plt.subplots(2, 2, figsize=(13, 8))
    for ax, sensor in zip(axes.flat, selected):
        for engine_id in engine_ids:
            group = train.loc[train[ID_COL] == engine_id].sort_values(CYCLE_COL)
            ax.plot(group[CYCLE_COL], group[sensor], linewidth=1.1,
                    alpha=0.85, label=f"Engine {engine_id}")
        ax.set_title(sensor)
        ax.set_xlabel("Cycle")
        ax.set_ylabel("Sensor value")
        ax.grid(alpha=0.25)
    axes.flat[0].legend(fontsize=7, ncol=2)
    fig.suptitle("Selected sensor trajectories across training engines")
    fig.tight_layout()
    fig.savefig(FIGURE_DIR / "03_selected_sensor_trajectories.png", dpi=160)
    plt.close(fig)


def add_training_rul(train):
    out = train.copy()
    final_cycle = out.groupby(ID_COL)[CYCLE_COL].transform("max")
    out["rul"] = final_cycle - out[CYCLE_COL]
    return out


def save_sensor_rul_correlations(train_rul):
    correlations = train_rul[SENSOR_COLS].corrwith(train_rul["rul"]).dropna()
    correlations = correlations.sort_values()
    fig, ax = plt.subplots(figsize=(10, 7))
    colors = ["#b45309" if value < 0 else "#2563eb" for value in correlations.values]
    ax.barh(correlations.index, correlations.values, color=colors)
    ax.axvline(0, color="black", linewidth=0.8)
    ax.set(title="Pearson correlation between sensors and derived training RUL",
           xlabel="Pearson correlation with RUL", ylabel="Sensor")
    ax.grid(axis="x", alpha=0.25)
    fig.tight_layout()
    fig.savefig(FIGURE_DIR / "04_sensor_rul_correlations.png", dpi=160)
    plt.close(fig)
    return correlations.sort_values(key=lambda x: x.abs(), ascending=False)


def save_setting_effects(train_rul):
    # Settings are inspected as observed covariates, not treated as causal drivers.
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.3))
    for ax, setting in zip(axes, SETTING_COLS):
        ax.scatter(train_rul[setting], train_rul["rul"], s=7, alpha=0.25)
        ax.set_title(setting)
        ax.set_xlabel("Observed setting value")
        ax.set_ylabel("Derived RUL (cycles)")
        ax.grid(alpha=0.2)
    fig.suptitle("Operating settings versus derived training RUL")
    fig.tight_layout()
    fig.savefig(FIGURE_DIR / "05_operating_settings_vs_rul.png", dpi=160)
    plt.close(fig)


def fmt_num(value, digits=4):
    if pd.isna(value):
        return "undefined (zero variance)"
    return f"{value:.{digits}f}"


def build_report(train, test, counts, correlations):
    train_rul = add_training_rul(train)
    sensor_std = train[SENSOR_COLS].std(ddof=0)
    unique_counts = train[SENSOR_COLS].nunique(dropna=False)
    constant = [s for s in SENSOR_COLS if unique_counts[s] == 1]
    near_constant = [s for s in SENSOR_COLS if unique_counts[s] == 2]
    setting_summary = []
    for setting in SETTING_COLS:
        std = train[setting].std(ddof=0)
        corr = train_rul[setting].corr(train_rul["rul"])
        setting_summary.append(
            f"| `{setting}` | {train[setting].nunique()} | {fmt_num(std)} | {fmt_num(corr)} |"
        )

    top = correlations.head(8)
    top_lines = [
        f"| `{sensor}` | {fmt_num(value)} |"
        for sensor, value in top.items()
    ]
    cycle_min, cycle_max = int(counts.min()), int(counts.max())
    cycle_mean = counts.mean()
    constant_text = ", ".join(f"`{s}`" for s in constant) if constant else "None identified"
    near_text = ", ".join(f"`{s}`" for s in near_constant) if near_constant else "None identified"

    report = f"""# FD001 Exploratory Data Analysis (Stage 2)

## Scope and reproducibility

- **Dataset:** NASA C-MAPSS FD001 processed CSVs.
- **Training table:** {len(train):,} rows; {train[ID_COL].nunique()} engines.
- **Test table:** {len(test):,} rows; {test[ID_COL].nunique()} engines.
- **Training cycles per engine:** minimum {cycle_min}, maximum {cycle_max}, mean {cycle_mean:.2f}.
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

Training trajectories range from **{cycle_min} to {cycle_max} cycles** (mean **{cycle_mean:.2f}**). Each row should therefore be interpreted as part of an engine-specific time series rather than an independent engine sample.

### 2. Constant and near-constant sensors

- **Constant in this training table (one unique value):** {constant_text}.
- **Near-constant by the simple two-unique-value check:** {near_text}.

These are descriptive screening results, not an automatic feature-removal decision. Check the same behavior on validation data before deciding whether to remove any feature.

### 3. Sensor–RUL relationships

The strongest absolute Pearson correlations in this run are:

| Sensor | Pearson correlation with derived RUL |
|---|---:|
{chr(10).join(top_lines)}

The sign indicates the direction of a linear association with the derived target. It does not establish causation, guarantee out-of-sample predictive value, or capture nonlinear and temporal relationships. Correlations are computed across rows, so rows from the same engine are repeated observations; they should not be treated as independent samples for inferential claims.

### 4. Operating settings

| Setting | Unique values | Standard deviation | Pearson correlation with RUL |
|---|---:|---:|---:|
{chr(10).join(setting_summary)}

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
"""
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(report, encoding="utf-8")


def main():
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    train, test = load_data()
    counts = save_cycle_counts(train)
    save_sensor_distributions(train)
    save_sensor_trajectories(train)
    train_rul = add_training_rul(train)
    correlations = save_sensor_rul_correlations(train_rul)
    save_setting_effects(train_rul)
    build_report(train, test, counts, correlations)
    print(f"EDA complete. Report: {REPORT_PATH}")
    print(f"Figures: {FIGURE_DIR}")
    print("Constant sensors:", [s for s in SENSOR_COLS if train[s].nunique() == 1])
    print("Two-value sensors:", [s for s in SENSOR_COLS if train[s].nunique() == 2])
    print("Top absolute sensor-RUL correlations:")
    print(correlations.head(8).to_string())


if __name__ == "__main__":
    main()
