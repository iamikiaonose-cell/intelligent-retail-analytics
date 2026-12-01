# Case study · Intelligent Retail Business Analytics System

## Business question

How could a retail operations team review performance, plan the next four weeks, prioritize unusual transactions and identify customer groups for retention experiments?

## Implementation

The pipeline generated 48,786 orders over 2023–2025 and loaded them into a constrained SQLite schema. Daily and monthly views support analysis by channel. Customer-level aggregation produces recency, frequency and monetary value. The dashboard combines these views with a 28-day forecast, alert review and a gross-profit scenario calculator.

| Analysis | Verified result |
|---|---|
| Net merchandise revenue | $3,288,309.45 |
| Gross profit before overhead | $1,061,723.45 |
| Exploratory weekend comparison | Weekends averaged $800 more daily revenue across 156 complete matched weeks |
| Four-week block bootstrap | Approximate 95% interval of $693 to $889 for the average weekend difference |
| Forecast backtests | Gradient boosting MAE of $684/day versus $830/day for weekly seasonal naïve over 84 days |
| Alert evaluation | 66 flagged out of 5,397 held-out orders, with 100.0% precision and 95.7% recall against 69 injected labels |
| Customer segmentation | Four K-means groups, with an in-sample silhouette score of 0.344 |

## Analytical choices

Forecast features use the calendar alone. The pipeline trains on days before each 28-day evaluation window. The seasonal baseline repeats the last observed week. The lower-MAE method is then fit on the full history. The same three folds select the model and estimate its error, so performance on an untouched future period remains unmeasured. The daily bands use the 90th percentile of absolute backtest errors and have no independent coverage guarantee.

The anomaly model learns from rows before the final 90 days using units, discount and order loss. Injected labels are read only for evaluation and represent an intentionally distinct pattern. Alert precision on live retail data could be far lower. The segments apply log transforms and standardization to skewed RFM measures, then fit K-means with four prespecified clusters. Their separation is modest, and stability on future cohorts remains untested.

## How a manager could use it

Use the revenue outlook to frame staffing and purchasing discussions. Review unusual orders against promotion rules and known wholesale transactions. Use the RFM profiles to propose a retention pilot and measure response against a comparison group. Volume and unit-cost sliders show exposure under stated assumptions. The observed weekend difference reflects the synthetic generator's design and cannot estimate a real intervention effect.

This portfolio case documents measured project outputs. It contains no client engagement or realized business impact.
