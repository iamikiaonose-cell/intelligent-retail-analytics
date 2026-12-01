# Data dictionary

Every record is synthetic. The generator uses seed 42 and creates daily order volume with trend, weekend uplift and a November–December increase. Customer purchase propensity varies. The three merchandise categories each use a fixed list price and cost. Each order ID represents one product purchase, sometimes with multiple units.

| File | Key fields |
|---|---|
| customers.csv | Integer customer ID and simulated region |
| orders.csv | Order ID, ISO day, customer ID, channel, category, positive units, price and cost in cents, integer discount percentage |
| injected_anomalies.csv | IDs with generated high quantities and deep discounts. Used to evaluate the detector |
| daily.csv | Date and channel totals for orders, revenue and cost |
| forecast.csv | Date, USD point estimate and lower and upper daily error bands |
| customer_segments.csv | Active customer ID, order frequency, spend in cents, recency in days and zero-based segment ID |
| segment_profiles.csv | Cluster count and median RFM values |
| alerts.csv | Flagged orders from the final 90 days and Isolation Forest decision score. Lower scores are more unusual |

Net merchandise revenue equals quantity times list price after discount, rounded down to integer cents per order under the SQLite expression. Gross profit subtracts product cost. The dataset excludes refunds, tax, payment fees, overhead, inventory constraints and customer identities.

Dashboard channel and period filters control sales KPIs, monthly revenue and the scenario calculator. The forecast, segments and alert table cover the full defined project population. The simulation scales baseline revenue by volume, then subtracts baseline cost multiplied by volume and unit-cost changes. Both change inputs are percentages.

The exploratory `sales_breakdown.csv` contains counts, units, revenue, gross profit, median order value and mean discount by channel and category. `metrics.json` includes each forecast fold's dates and errors, the paired-week result and model metrics.
