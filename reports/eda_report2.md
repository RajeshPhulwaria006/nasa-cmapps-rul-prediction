# Stage 2 --- Exploratory Data Analysis (EDA)

**Project:** NASA C-MAPSS Remaining Useful Life (RUL) Prediction\
**Dataset:** FD001 training split

## 1. Scope

This report summarizes the observed sensor--RUL correlations and the six
sensor trajectories plotted for five sample engines. It also records
constant sensors and operating-setting observations. This is exploratory
analysis, not model evaluation.

## 2. RUL label

Training RUL was derived per engine as:

`RUL = maximum observed training cycle for that engine - current cycle`

These are uncapped labels derived from the training observations.
Results describe association with this label, not a direct measurement
of physical damage.

## 3. Strongest sensor--RUL correlations

The following Pearson correlations are ranked by absolute value.

    Rank Sensor          Correlation with RUL Direction
  ------ ------------- ---------------------- -----------
       1 `sensor_11`                   -0.696 Negative
       2 `sensor_4`                    -0.679 Negative
       3 `sensor_12`                   +0.672 Positive
       4 `sensor_7`                    +0.657 Positive
       5 `sensor_15`                   -0.643 Negative
       6 `sensor_21`                   +0.636 Positive
       7 `sensor_20`                   +0.629 Positive
       8 `sensor_2`                    -0.607 Negative
       9 `sensor_17`                   -0.606 Negative
      10 `sensor_3`                    -0.585 Negative

Correlation strength depends on the absolute value, not the sign. Thus,
`sensor_11` (-0.696) has a slightly stronger linear association with RUL
than `sensor_12` (+0.672).

A negative correlation means that higher sensor values tend to occur
with lower RUL; a positive correlation means that higher sensor values
tend to occur with higher RUL. These are associations, not causal
explanations.

## 4. Constant and low-variability sensors

The previous variability check identified these constant training
sensors:

-   `sensor_1`
-   `sensor_5`
-   `sensor_10`
-   `sensor_16`
-   `sensor_18`
-   `sensor_19`

`sensor_6` had only two unique values in that check. Constant features
have no variance in the analyzed data, so Pearson correlation is
undefined and may appear blank/NaN in a heatmap. Recheck the current
processed CSV before making preprocessing decisions.

## 5. Sensor trajectories

The figure below plots six selected sensors across five sample training
engines.

![Selected sensor trajectories across five training
engines](./figures/selected_abs_sensor_trajectories.png)

### Visual observations

-   `sensor_11` and `sensor_4` generally rise over later observed cycles
    in the plotted engines.
-   `sensor_12`, `sensor_7`, and `sensor_21` generally decline,
    especially in later cycles.
-   `sensor_15` shows an overall upward tendency with substantial
    fluctuations.
-   Trends are noisy, not strictly monotonic, and differ between
    engines.

These observations broadly match the signs of the pooled sensor--RUL
correlations. The figure includes only five engines, so it does not
establish that these patterns hold for every engine.

## 6. Operating settings

In the heatmap, `setting_1` and `setting_2` had correlations with RUL
close to zero. `setting_3` had an undefined/blank correlation,
consistent with a constant feature in the analyzed data; confirm this
with a variability check.

Near-zero Pearson correlation does not rule out nonlinear relationships
or interactions with sensors.

## 7. Key findings

1.  `sensor_11`, `sensor_4`, `sensor_12`, `sensor_7`, `sensor_15`, and
    `sensor_21` have the strongest absolute correlations among the
    listed sensors.
2.  The strongest negative correlations are `sensor_11` (-0.696) and
    `sensor_4` (-0.679); the strongest positive correlations are
    `sensor_12` (+0.672) and `sensor_7` (+0.657).
3.  Six sensors were constant in the previous variability check:
    `sensor_1`, `sensor_5`, `sensor_10`, `sensor_16`, `sensor_18`, and
    `sensor_19`.
4.  The five-engine trajectories broadly support the pooled correlation
    directions, while showing substantial noise and differences between
    engines.
5.  `setting_1` and `setting_2` have near-zero linear correlations with
    RUL; `setting_3` has an undefined/blank correlation.

## 8. Limitations

-   Pearson correlation captures linear association only.
-   Multiple rows come from each engine, so observations are repeated
    and not independent.
-   Pooled correlations may reflect within-engine trends and differences
    between engines.
-   The trajectory plot shows five sample engines, not the entire
    training set.
-   RUL is derived from each engine's final observed training cycle and
    is uncapped.
-   Correlation does not establish causation or prove predictive
    performance.

## 9. Recommended next checks

1.  Calculate within-engine sensor--cycle correlations and summarize how
    consistently trends appear across engines.
2.  Recheck constant and low-variability features from the current
    processed CSV.
3.  Inspect sensor distributions and operating-setting ranges.
4.  During modeling, use an engine-level validation split to avoid
    placing observations from the same engine in both training and
    validation.

------------------------------------------------------------------------

*This report records exploratory observations only. Feature selection
and model evaluation should be documented separately.*
