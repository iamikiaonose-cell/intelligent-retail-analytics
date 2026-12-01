# Retail executive brief

**Demonstration using synthetic data.** Historical period: 2023–2025. Currency: USD.

| Indicator | Result |
|---|---:|
| Orders | 48,786 |
| Net merchandise revenue | $3,288,309.45 |
| Gross profit before overhead | $1,061,723.45 |
| Next 28 days, predicted revenue | $101,837 |
| Forecast model MAE | $684/day |
| Weekly baseline MAE | $830/day |

The pipeline selected **Gradient boosting** using three chronological 28-day backtests.
Forecast bounds describe typical daily error observed in those folds. Coverage has
not been independently calibrated, and daily bounds should not be summed.

Weekend daily revenue averaged $800 higher than weekday daily
revenue across 156 complete weeks. The approximate four-week block
bootstrap 95% interval was $693 to $889. The synthetic generator
builds in weekend traffic. This comparison does not estimate a staffing or promotion effect.

The detector flagged 66 orders across 5,397 held-out orders
with 100.0% precision and 95.7% recall against
injected labels. Review flags as unusual transactions. The four customer segments
had a silhouette score of 0.344 on log-scaled RFM features.

**Management use.** Use the forecast as a planning reference, review high-scoring
alerts in context, and use segment profiles to design a measurable retention pilot.
The scenario calculator assumes proportional channel-level sales and cost changes
and excludes overhead, capacity constraints and demand elasticity.
