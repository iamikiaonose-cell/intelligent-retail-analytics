# Verification record

Verified with Python 3.12 and the dependency versions in `requirements.txt`.

- Four Python integration tests passed. They rebuilt the pipeline and checked database integrity, foreign keys, sample SQL queries, source-to-report reconciliation, failed-load rollback, forecast dates and backtests, statistical outputs, anomaly metrics and cluster counts.
- Two Node.js tests passed. They checked filtered and unfiltered dashboard totals and the gross-profit scenario formula.
- A local HTTP smoke check returned successful responses for the home page, the site, CSS, dashboard code and data, both CSV downloads and linked Markdown documents.
- The Chromium browser smoke test could not launch. The local browser wrapper had no binary and the environment blocked the browser download. The test script is included for use on a machine with Chromium.
- The website is packaged for local use and deployment. No public site, GitHub repository, scheduled job or hosted assistant is active.
