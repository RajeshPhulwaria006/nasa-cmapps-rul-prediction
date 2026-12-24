
# Case Study: Sensor–RUL Relationships in NASA C-MAPSS

## 1. Objective

The objective of this analysis is to investigate the relationship between engine sensor measurements and Remaining Useful Life (RUL) in the NASA C-MAPSS turbofan degradation dataset.

The analysis progresses from pooled sensor visualizations across multiple subsets to a focused investigation of FD001. The findings help identify candidate features for the initial RUL prediction baseline.

## 2. Dataset and Target

The C-MAPSS dataset contains time-series measurements collected from simulated turbofan engines operating until degradation reaches the end of the recorded run.

For each training engine, RUL was calculated as:

\[
RUL_{i,t} = T_i - t
\]

where:
- \(T_i\) is the final recorded cycle of engine \(i\).
- \(t\) is the current cycle.
- RUL = 0 at the final recorded training cycle.

Each observation contains engine operating settings and sensor measurements.

**Important:** Engine IDs repeat across subsets. Engines must therefore be identified using both `subset` and `engine_id` when combining FD001–FD004.

## 3. Analysis I: Pooled Sensor–RUL Visualizations

The initial scatter plots examined six sensors against RUL across the combined dataset.

| Sensor | Pearson correlation | Initial observation |
|---|---:|---|
| `sensor_14` | -0.065 | Very weak pooled linear association |
| `sensor_11` | -0.045 | Very weak pooled linear association |
| `sensor_4` | -0.032 | Very weak pooled linear association |
| `sensor_16` | -0.031 | Nearly constant sensor with limited variation |
| `sensor_15` | -0.029 | Very weak pooled linear association |
| `sensor_17` | -0.021 | Very weak pooled linear association |

*These values are from the initial pooled analysis and should not be interpreted as FD001-only correlations.*

### Key visual observations

- Several scatter plots contained distinct horizontal bands rather than a single continuous distribution.
- `sensor_16` exhibited very limited variation, making it a candidate for exclusion after checking its variance within each subset.
- The red regression lines were nearly flat, indicating weak overall linear associations in the pooled data.
- A weak pooled correlation does not necessarily mean that a sensor lacks predictive information.

### Interpretation

Pooling multiple subsets can obscure relationships because operating conditions, fault modes, and engine-specific trajectories differ.

Consequently, these correlations are useful for exploratory screening but are insufficient for final feature selection.

## 4. Analysis II: FD001 Sensor–RUL Scatter Plots

The next analysis isolated FD001 and examined four sensors in greater detail.

### 4.1 `sensor_11` vs RUL

**Observed pattern:**
- The sensor values generally increase as RUL approaches zero.
- The relationship is visibly nonlinear, with a steeper change at lower RUL and a flatter region at higher RUL.
- Substantial scatter remains at similar RUL values.

**Finding:** `sensor_11` is a promising candidate feature because its measurements exhibit a clear association with RUL.

### 4.2 `sensor_4` vs RUL

**Observed pattern:**
- Higher sensor values occur more frequently at lower RUL.
- The overall trend decreases as RUL increases.
- The relationship appears curved rather than perfectly linear.

**Finding:** `sensor_4` is another promising feature. Its predictive contribution should be evaluated alongside other sensors.

### 4.3 `sensor_14` vs RUL

**Observed pattern:**
- Sensor values show a broad distribution at low RUL.
- The distribution becomes narrower as RUL increases.
- The fitted linear trend is relatively shallow.

**Finding:** The global relationship is weaker than those of `sensor_11` and `sensor_4`. However, the changing spread may contain information that a simple linear correlation does not capture.

### 4.4 `sensor_17` vs RUL

**Observed pattern:**
- Measurements form distinct horizontal bands.
- The sensor exhibits a downward overall trend as RUL increases.
- Considerable overlap exists between observations at different RUL values.

**Finding:** Discrete sensor values can still carry useful predictive information. The sensor should not be discarded solely because its measurements are quantized.

## 5. Analysis III: Pearson and Spearman Correlations in FD001

Pearson correlation measures linear association, whereas Spearman correlation measures rank-based monotonic association.

The following values were calculated from the FD001 training observations.

| Sensor | Pearson | Spearman | Interpretation |
|---|---:|---:|---|
| `sensor_11` | -0.696 | -0.718 | Strong negative association |
| `sensor_4` | -0.679 | -0.702 | Strong negative association |
| `sensor_17` | -0.606 | -0.629 | Strong negative association |
| `sensor_14` | -0.307 | -0.202 | Weaker overall association |

### Key findings

1. **`sensor_11` has the strongest association among the four investigated sensors.** Both correlation measures indicate that higher sensor values tend to correspond to lower RUL.

2. **`sensor_4` shows a similar relationship.** Its Pearson and Spearman correlations are both strongly negative.

3. **`sensor_17` remains informative despite its discrete measurements.** Its correlations are substantially stronger than those observed in the initial pooled analysis.

4. **`sensor_14` has a weaker relationship with RUL.** Its Spearman correlation is closer to zero than its Pearson correlation, suggesting that the relationship is not strongly monotonic across the entire dataset.

5. **The pooled and subset-specific results differ considerably.** This supports investigating each subset separately before making conclusions about sensor relevance.

These associations do not establish causality or guarantee improved model performance.

## 6. Important Methodological Considerations

### Pooled observations are not independent engine histories

Each engine contributes multiple cycle-level observations. Correlations calculated over all rows combine within-engine changes with differences between engines.

Therefore, the reported correlations should not be interpreted as independent statistical evidence from thousands of separate engines.

### Correlation does not measure predictive performance

A sensor can have a strong correlation with RUL but add little value if other features already provide similar information.

Conversely, a sensor with a weaker individual correlation may improve predictions through nonlinear relationships or interactions with other features.

### Validation must be engine-aware

Randomly splitting individual rows can place cycles from the same engine in both training and validation sets.

The baseline experiment should instead hold out entire engines to assess generalization to unseen engines.

## 7. Implications for Baseline Model Development

The exploratory analysis supports the following initial strategy:

- Begin with FD001.
- Use the sensor measurements and operating settings as candidate features.
- Establish Linear Regression as a simple reference model.
- Compare it with a Random Forest Regressor to capture nonlinear patterns.
- Split training and validation data by engine ID.
- Evaluate MAE and RMSE on held-out engines.
- Compare feature sets using validation performance rather than correlation rankings alone.

A separate experiment can investigate whether adding cycle information improves prediction. Feature selection and model tuning should be based on validation results.

The official test labels should remain untouched during model development and feature selection.

## 8. Conclusion

The exploratory analysis demonstrates that sensor–RUL relationships can look substantially different when multiple C-MAPSS subsets are pooled together.

Within FD001, `sensor_11`, `sensor_4`, and `sensor_17` exhibit relatively strong negative Pearson and Spearman correlations with RUL. `sensor_14` shows a weaker overall association but may still provide complementary information.

The scatter plots also reveal nonlinear trends, discrete sensor measurements, and considerable variability at similar RUL values.

**The next step is to establish a reproducible baseline model and determine whether these observed sensor relationships translate into accurate predictions on unseen engines.**

The correlations provide a starting point for feature investigation, not a substitute for predictive validation.
