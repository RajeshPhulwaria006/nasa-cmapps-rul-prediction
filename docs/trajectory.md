# NASA C-MAPSS RUL Prediction — Project Trajectory

**Goal:** Build a reproducible Remaining Useful Life (RUL) prediction system for NASA's simulated turbofan engine data, starting with FD001 and progressing to all four subsets.

**MVP:** An evaluated offline pipeline that predicts RUL for held-out engines, reports MAE/RMSE, explains errors, and can reload the trained model for inference.

## Stage 0 — Project Setup
**Goal:** Create a clean, reproducible workspace.

**Workflow**
- Create the repository and Python virtual environment.
- Extract `CMAPSSData.zip` into `data/raw/`.
- Install core dependencies: pandas, NumPy, Matplotlib, Seaborn, scikit-learn, Jupyter; add PyTorch later if needed.
- Add a README, requirements file, and `.gitignore`.

**Checkpoint**
- Dataset files and environment are verified; project structure and setup instructions are documented.

**Insight:** Reproducibility is part of the experiment. Keep raw data out of Git when size or redistribution permissions make that appropriate.

## Stage 1 — Data Audit
**Goal:** Understand and validate the raw files.

**Workflow**
- Load FD001 train/test files with 26 columns: engine ID, cycle, 3 operating settings, and 21 sensors.
- Check shapes, data types, missing/infinite values, duplicates, engine counts, and cycle ordering.
- Verify one official RUL label per test engine.
- Record results in `reports/data_audit.md`.

**Checkpoint**
- FD001 counts match the supplied files: 100 training engines, 100 test engines, 20,631 training rows, 13,096 test rows, and 100 test RUL labels.
- Any unexpected parsing or integrity issue is explained.

**Insight:** Rows belong to engine trajectories; observations from the same engine are not independent.

## Stage 2 — Exploratory Data Analysis (EDA)
**Goal:** Identify possible degradation signals and data quirks.

**Workflow**
- Plot training cycles per engine and sensor distributions.
- Identify constant or near-constant sensors.
- Plot selected sensors over time for multiple engines.
- Inspect sensor–RUL correlations and operating-setting effects.
- Save at least three useful figures and evidence-backed findings.

**Checkpoint**
- EDA report includes plots, observations, and limitations; correlations are not presented as proof of causation.

**Insight:** Sensor trends over time can reveal patterns that a single row cannot; high variance alone does not imply predictive value.

## Stage 3 — RUL Targets and Validation Design
**Goal:** Construct correct targets and prevent leakage.

**Workflow**
- For each training engine, compute uncapped RUL as `max_cycle_for_engine - current_cycle`.
- Verify the final training cycle has RUL 0.
- Understand that each test RUL label refers to the engine's final observed test cycle.
- Create validation splits by engine ID, not by randomly splitting rows.
- Keep official test labels untouched during feature/model selection.

**Checkpoint**
- Target values are validated; no engine overlaps between training and validation; test data is reserved for final evaluation.

**Insight:** A leakage-free evaluation is necessary to know whether the model generalizes to unseen engines.

## Stage 4 — Baseline Models
**Goal:** Establish a credible performance reference.

**Workflow**
- Train a median/constant baseline, Linear or Ridge Regression, and Random Forest on FD001.
- Evaluate with the same engine-held-out validation design.
- Calculate MAE and RMSE.
- Save predictions, metrics, seeds, and model configurations.

**Checkpoint**
- A comparison table and predicted-versus-actual plot exist; no performance numbers are invented or reported without running experiments.

**Insight:** Every more complex model should be compared against a simple baseline.

## Stage 5 — Controlled Feature Experiments
**Goal:** Test whether better representations improve RUL estimates.

**Workflow**
- Compare uncapped RUL with a capped target such as `min(RUL, 125)`.
- Try rolling means, standard deviations, and recent sensor changes over several window lengths.
- Compare all usable sensors with a reduced sensor set.
- Test scaling or operating-condition-aware preprocessing where appropriate.
- Fit preprocessing only on training data and log each experiment.

**Checkpoint**
- An experiment table records features, target definition, model, validation MAE/RMSE, and observations.
- Keep the best validation configuration without assuming complexity means improvement.

**Insight:** Controlled experiments show which choices help and why; changing many things at once makes results hard to interpret.

## Stage 6 — Official Test Evaluation and MVP Freeze
**Goal:** Produce a defensible result on FD001's official test set.

**Workflow**
- Select the model/configuration using validation results only.
- Refit using the designated training data.
- Generate one prediction per FD001 test engine.
- Compare predictions with `RUL_FD001.txt`.
- Report MAE, RMSE, optionally the NASA asymmetric score, and error analysis.
- Save the model, preprocessing pipeline, configuration, predictions, and report.

**Checkpoint — MVP**
- Reproducible end-to-end training/evaluation.
- Engine-level validation with no overlap.
- Exactly 100 FD001 test predictions.
- Metrics and prediction/error plots.
- Reloadable model and documented inference steps.

**Insight:** Honest error analysis is part of the result; explain difficult cases rather than hiding them.

## Stage 7 — Advanced Sequence Modeling
**Goal:** Test whether an LSTM learns useful temporal patterns beyond engineered features.

**Workflow**
- Create sliding windows separately within each engine.
- Train an LSTM in PyTorch.
- Compare it with the frozen baseline under the same validation protocol.
- Test a small set of window lengths and training settings.
- Record performance, runtime, model size, and failure cases.
- Extend experiments to FD002–FD004 after FD001 is reliable.

**Checkpoint**
- A fair comparison explains whether sequence modeling provides a meaningful, consistent improvement.

**Insight:** Deep learning is a hypothesis to test, not an automatic upgrade over classical ML.

## Stage 8 — API, Dashboard, and Delivery
**Goal:** Make the validated model usable outside a notebook.

**Workflow**
- Package preprocessing and inference with the trained model.
- Create a FastAPI endpoint such as `POST /predict`.
- Validate input columns, order, and required history length.
- Return predicted RUL and model version.
- Add tests for valid/invalid inputs and model loading.
- Build a simple Streamlit dashboard for sensor history and predictions.
- Optionally add Docker and CI.

**Checkpoint**
- A user can run the application, provide an engine history, and receive a prediction without manually running a notebook.

**Insight:** A usable ML system includes data validation, preprocessing, reproducibility, and clear communication of model limitations—not just a model file.

## Suggested Sequence and Timebox

| Stage | Suggested time |
|---|---:|
| 0. Setup | 0.5–1 day |
| 1. Data audit | 1 day |
| 2. EDA | 2–3 days |
| 3. Targets and validation | 1 day |
| 4. Baselines | 2–3 days |
| 5. Feature experiments | 2–4 days |
| 6. MVP evaluation | 1–2 days |
| 7. LSTM and broader subsets | 3–6+ days |
| 8. API/dashboard | 2–5 days |

These are estimates, not deadlines. Finish Stages 0–6 before expanding scope.

## MVP Definition of Done

- [ ] FD001 data audit and EDA documented.
- [ ] RUL targets verified.
- [ ] Engine-level validation split implemented.
- [ ] At least three baseline models compared.
- [ ] Feature experiments recorded.
- [ ] Official FD001 test predictions and MAE/RMSE reported.
- [ ] Error analysis and limitations documented.
- [ ] Training and inference are reproducible.
- [ ] Model and configuration can be reloaded.

## Important Limitations

C-MAPSS is simulated engine data, not real commercial-aircraft operational telemetry. Good benchmark performance does not establish aircraft safety or guarantee real-world transfer. Treat RUL as an estimate, and clearly document validation design, target choices, and dataset limitations.
