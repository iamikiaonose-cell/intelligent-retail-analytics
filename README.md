# Intelligent Retail Business Analytics System

**Ezekiel Oga · Project 1 · Synthetic portfolio demonstration**
[Open the live retail analytics dashboard](https://iamikiaonose-cell.github.io/intelligent-retail-analytics/site/#dashboard)

**Try the demo:** Select **Online** and **2023–2025** to see 20,887 orders and $1.42 million in net revenue from the synthetic dataset.

An end-to-end retail analytics project with a static portfolio website, interactive dashboard, SQLite warehouse, forecasting, anomaly detection, customer segmentation and automated reporting. The included run contains 48,786 generated order lines, each representing one order.

## Open the demo

Extract the archive and open **site/index.html** in a browser. The packaged snapshot works offline. Run a local static server from the repository root if your browser restricts local file access.

```bash
python -m http.server 8000 --bind 127.0.0.1
```

Visit http://127.0.0.1:8000/site/. Keep the sibling `outputs` and `docs` folders in place.

## Rebuild and test

Use Python 3.12. On macOS and Linux, activate with `source .venv/bin/activate`. On Windows PowerShell, use `.venv\Scripts\Activate.ps1`.

```bash
python -m venv .venv
python -m pip install -r requirements.txt
python retail.py
python -m unittest discover -s tests -v
node --test tests/dashboard.cjs
```

For the optional Chromium smoke test, install Node.js, Playwright and its browser, then run the script.

```bash
npm install --no-save playwright
npx playwright install chromium
node tests/browser.cjs
```

## Data flow

1. Generate seeded customer and order CSVs and a separate anomaly truth file.
2. Validate column types, categories and ISO dates, then load SQLite with foreign keys and numeric constraints.
3. Aggregate sales in SQL. Analyze weekly revenue, train and evaluate forecasts, score anomalies and segment active customers in Python.
4. Export CSVs, metrics, dashboard data and an executive brief. The dashboard uses static files and calculates scenarios in the browser.

| Item | Purpose |
|---|---|
| [retail.py](retail.py) | Generator, ETL, analysis and report builder |
| [SQL schema](sql/schema.sql) and [queries](sql/analysis.sql) | Warehouse and sample management queries |
| [Case study](docs/case-study.md) | Methods, observed results and limitations |
| [Data dictionary](docs/data.md) | Input schema and KPI definitions |
| [Deployment](docs/deployment.md) | Static hosting and job scheduling |
| [Assistant configuration](docs/assistant.md) | Private assistant setup and acceptance checks |
| [Prompt library](docs/prompts.md) | Copy-ready templates for recurring tasks |
| [Consulting packages](docs/services.md) | Service scopes and acceptance criteria |

The simulated history ends December 31, 2025. Its 28-day forecast starts January 1, 2026 and represents the next period relative to that simulated cutoff.

## More portfolio projects

**Customer Retention and Churn Analytics** — Built a Python churn model
using 6,000 synthetic subscription records. On held-out data, the model
identified 35 simulated cancellations among its top 100 ranked customers,
compared with 31 using a least-active-first rule.

[Live dashboard](https://iamikiaonose-cell.github.io/customer-retention-analytics/churn_dashboard.html) · [Source code](https://github.com/iamikiaonose-cell/customer-retention-analytics)
