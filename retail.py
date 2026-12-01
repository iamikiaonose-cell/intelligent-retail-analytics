"""Build a deterministic synthetic retail analytics snapshot."""
import argparse
import json
import os
from pathlib import Path
import sqlite3
import tempfile

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.cluster import KMeans
from sklearn.ensemble import HistGradientBoostingRegressor, IsolationForest
from sklearn.metrics import mean_absolute_error, precision_score, recall_score, silhouette_score
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parent
ORDER_COLUMNS = "id day customer_id channel category units price_cents cost_cents discount".split()


def generate(folder, seed=42):
    rng = np.random.default_rng(seed)
    customer_ids = np.arange(1, 1201)
    customers = pd.DataFrame({"id": customer_ids, "region": rng.choice(
        ["North", "South", "East", "West"], len(customer_ids))})
    propensity = rng.lognormal(0, 1.1, len(customers))
    rows, labels = [], []
    products = [("Home", 4500, 2600), ("Tech", 12500, 8100), ("Essentials", 1800, 900)]
    for index, date in enumerate(pd.date_range("2023-01-01", "2025-12-31")):
        holiday = date.month in (11, 12)
        volume = rng.poisson(30 + index / 65 + 12 * (date.dayofweek >= 5) + 16 * holiday)
        for customer in rng.choice(customer_ids, volume, p=propensity / propensity.sum()):
            category, price, cost = products[rng.choice(3, p=[.34, .19, .47])]
            channel = rng.choice(["Store", "Online"], p=[.57, .43])
            units = int(rng.choice([1, 2, 3, 4], p=[.66, .24, .08, .02]))
            discount = int(rng.choice([0, 10, 20], p=[.6, .3, .1]))
            unusual = rng.random() < .012
            if unusual:
                units, discount = int(rng.integers(8, 22)), int(rng.choice([45, 70, 85]))
            order_id = len(rows) + 1
            rows.append((order_id, date.date().isoformat(), customer, channel, category,
                         units, price, cost, discount))
            if unusual:
                labels.append(order_id)
    customers.to_csv(folder / "customers.csv", index=False)
    pd.DataFrame(rows, columns=ORDER_COLUMNS).to_csv(folder / "orders.csv", index=False)
    pd.DataFrame({"id": labels}).to_csv(folder / "injected_anomalies.csv", index=False)


def load(source, destination):
    customers = pd.read_csv(source / "customers.csv", keep_default_na=False)
    orders = pd.read_csv(source / "orders.csv", keep_default_na=False)
    if list(customers) != ["id", "region"] or list(orders) != ORDER_COLUMNS:
        raise ValueError("Unexpected CSV columns")
    if customers.empty or orders.empty:
        raise ValueError("Both tables require records")
    dates = pd.to_datetime(orders.day, format="%Y-%m-%d", errors="raise")
    if not dates.dt.strftime("%Y-%m-%d").equals(orders.day):
        raise ValueError("Order dates must use YYYY-MM-DD")
    for frame, columns in [(customers, ["id"]), (orders, ORDER_COLUMNS[:1] +
                           ORDER_COLUMNS[2:3] + ORDER_COLUMNS[5:])]:
        if any(not pd.api.types.is_integer_dtype(frame[name]) for name in columns):
            raise ValueError("Expected integer IDs, units, prices, costs and discounts")
    if not orders.channel.isin(["Store", "Online"]).all() or not orders.category.isin(
            ["Home", "Tech", "Essentials"]).all() or customers.region.eq("").any():
        raise ValueError("Invalid channel, category or region")
    with tempfile.TemporaryDirectory(dir=destination.parent) as staging:
        database = Path(staging) / "retail.sqlite"
        with sqlite3.connect(database) as conn:
            conn.executescript((ROOT / "sql/schema.sql").read_text())
            conn.executemany("INSERT INTO customers VALUES (?,?)", customers.itertuples(index=False, name=None))
            conn.executemany("INSERT INTO orders VALUES (?,?,?,?,?,?,?,?,?)", orders.itertuples(index=False, name=None))
        conn.close()
        os.replace(database, destination)


def calendar(dates):
    return np.column_stack([(dates - pd.Timestamp("2023-01-01")).days,
                            dates.dayofweek, dates.month, dates.dayofyear,
                            dates.month.isin([11, 12])])


def forecast(revenue):
    dates, values = revenue.index, revenue.to_numpy()
    predictions, actual, baseline, folds = [], [], [], []
    for start in range(len(values) - 84, len(values), 28):
        model = HistGradientBoostingRegressor(max_iter=130, max_leaf_nodes=15, random_state=42)
        model.fit(calendar(dates[:start]), values[:start])
        predictions.extend(model.predict(calendar(dates[start:start + 28])))
        actual.extend(values[start:start + 28])
        baseline.extend(np.tile(values[start - 7:start], 4))
        folds.append({"start": dates[start].date().isoformat(),
                      "end": dates[start + 27].date().isoformat(),
                      "model_mae": mean_absolute_error(actual[-28:], predictions[-28:]),
                      "baseline_mae": mean_absolute_error(actual[-28:], baseline[-28:])})
    errors = np.abs(np.array(actual) - predictions)
    model_mae = mean_absolute_error(actual, predictions)
    naive_mae = mean_absolute_error(actual, baseline)
    future = pd.date_range(dates[-1] + pd.Timedelta(days=1), periods=28)
    model.fit(calendar(dates), values)
    chosen = "Gradient boosting" if model_mae < naive_mae else "Weekly seasonal baseline"
    estimate = model.predict(calendar(future)) if model_mae < naive_mae else np.tile(values[-7:], 4)
    if model_mae >= naive_mae:
        errors = np.abs(np.array(actual) - baseline)
    spread = float(np.quantile(errors, .9))
    output = pd.DataFrame({"day": future.strftime("%Y-%m-%d"), "estimate": estimate,
                           "low": np.maximum(0, estimate - spread), "high": estimate + spread})
    return output.round(2), {"model_mae": model_mae, "baseline_mae": naive_mae,
                             "selected": chosen, "evaluation_days": len(actual), "forecast_folds": folds}


def analyze(database, labels, output):
    with sqlite3.connect(database) as conn:
        sales = pd.read_sql_query("SELECT * FROM sales", conn, parse_dates=["day"])
        daily = pd.read_sql_query("SELECT * FROM daily ORDER BY day", conn)
    conn.close()
    dates = sales.day
    revenue = (sales.groupby("day").revenue_cents.sum() / 100).asfreq("D", fill_value=0)
    projected, metrics = forecast(revenue)

    features = sales.assign(loss=(sales.total_cost_cents - sales.revenue_cents) / 100)[
        ["units", "discount", "loss"]]
    split = dates.max() - pd.Timedelta(days=90)
    past = dates <= split
    detector = IsolationForest(contamination=.012, random_state=42)
    detector.fit(features.loc[past])
    flagged = detector.predict(features.loc[~past]) == -1
    truth = sales.loc[~past, "id"].isin(pd.read_csv(labels).id)
    alerts = sales.loc[~past].loc[flagged, ["id", "day", "channel", "units", "discount", "revenue_cents"]]
    alerts = alerts.assign(score=detector.decision_function(features.loc[~past])[flagged]).sort_values("score")

    rfm = sales.groupby("customer_id").agg(last=("day", "max"), frequency=("id", "size"),
                                             spend_cents=("revenue_cents", "sum"))
    rfm["recency"] = (dates.max() + pd.Timedelta(days=1) - rfm.pop("last")).dt.days
    scaled = StandardScaler().fit_transform(np.log1p(rfm[["recency", "frequency", "spend_cents"]]))
    rfm["segment"] = KMeans(n_clusters=4, n_init=20, random_state=42).fit_predict(scaled)
    profiles = rfm.groupby("segment").agg(customers=("frequency", "size"), recency=("recency", "median"),
                                          orders=("frequency", "median"), spend_cents=("spend_cents", "median"))

    weeks = revenue.resample("W-SUN").mean()
    weekday = revenue[revenue.index.dayofweek < 5].resample("W-SUN").mean()
    weekend = revenue[revenue.index.dayofweek >= 5].resample("W-SUN").mean()
    pairs = pd.concat([weekday, weekend], axis=1).dropna()
    sizes = revenue.resample("W-SUN").size()
    differences = (pairs.iloc[:, 1] - pairs.iloc[:, 0]).loc[sizes[sizes == 7].index]
    values = differences.to_numpy()
    # Resample contiguous four-week blocks to retain local dependence.
    rng = np.random.default_rng(42)
    starts = rng.integers(0, len(values) - 3, size=(4000, int(np.ceil(len(values)/4))))
    samples = values[(starts[:, :, None] + np.arange(4)).reshape(4000, -1)[:, :len(values)]]
    interval = np.quantile(samples.mean(axis=1), [.025, .975])
    stats_summary = {"weekly_pairs": len(values), "weekend_difference": float(values.mean()),
                     "block_bootstrap_95_ci": interval.tolist(),
                     "paired_t_p_value_exploratory": float(stats.ttest_1samp(values, 0).pvalue),
                     "weekly_average_revenue": float(weeks.mean())}
    metrics.update(orders=len(sales), revenue=float(revenue.sum()),
                   gross_profit=float((sales.revenue_cents - sales.total_cost_cents).sum() / 100),
                   alert_count=len(alerts), anomaly_precision=float(precision_score(truth, flagged, zero_division=0)),
                   anomaly_recall=float(recall_score(truth, flagged, zero_division=0)),
                   anomaly_test_orders=int((~past).sum()), anomaly_test_positives=int(truth.sum()),
                   silhouette=float(silhouette_score(scaled, rfm.segment)), statistics=stats_summary)
    breakdown = sales.assign(gross_profit_cents=sales.revenue_cents - sales.total_cost_cents).groupby(
        ["channel", "category"], as_index=False).agg(orders=("id", "size"), units=("units", "sum"),
        revenue_cents=("revenue_cents", "sum"), gross_profit_cents=("gross_profit_cents", "sum"),
        median_order_cents=("revenue_cents", "median"), mean_discount_pct=("discount", "mean"))
    for name, frame in {"sales_breakdown": breakdown, "forecast": projected, "daily": daily, "alerts": alerts,
                        "customer_segments": rfm.reset_index(), "segment_profiles": profiles.reset_index()}.items():
        frame.to_csv(output / f"{name}.csv", index=False)
    (output / "metrics.json").write_text(json.dumps(metrics, indent=2, allow_nan=False), encoding="utf-8")
    dashboard = dict(metrics=metrics, daily=daily.to_dict("records"), forecast=projected.to_dict("records"),
                     segments=profiles.reset_index().to_dict("records"),
                     alerts=json.loads(alerts.head(25).to_json(orient="records", date_format="iso")))
    (output / "dashboard.js").write_text("window.retail = " + json.dumps(dashboard, allow_nan=False) + ";", encoding="utf-8")
    return metrics, projected


def report(metrics, forecast_frame):
    m = metrics
    s = m["statistics"]
    low, high = s["block_bootstrap_95_ci"]
    return f"""# Retail executive brief

**Demonstration using synthetic data.** Historical period: 2023–2025. Currency: USD.

| Indicator | Result |
|---|---:|
| Orders | {m['orders']:,} |
| Net merchandise revenue | ${m['revenue']:,.2f} |
| Gross profit before overhead | ${m['gross_profit']:,.2f} |
| Next 28 days, predicted revenue | ${forecast_frame.estimate.sum():,.0f} |
| Forecast model MAE | ${m['model_mae']:,.0f}/day |
| Weekly baseline MAE | ${m['baseline_mae']:,.0f}/day |

The pipeline selected **{m['selected']}** using three chronological 28-day backtests.
Forecast bounds describe typical daily error observed in those folds. Coverage has
not been independently calibrated, and daily bounds should not be summed.

Weekend daily revenue averaged ${s['weekend_difference']:,.0f} higher than weekday daily
revenue across {s['weekly_pairs']} complete weeks. The approximate four-week block
bootstrap 95% interval was ${low:,.0f} to ${high:,.0f}. The synthetic generator
builds in weekend traffic. This comparison does not estimate a staffing or promotion effect.

The detector flagged {m['alert_count']} orders across {m['anomaly_test_orders']:,} held-out orders
with {m['anomaly_precision']:.1%} precision and {m['anomaly_recall']:.1%} recall against
injected labels. Review flags as unusual transactions. The four customer segments
had a silhouette score of {m['silhouette']:.3f} on log-scaled RFM features.

**Management use.** Use the forecast as a planning reference, review high-scoring
alerts in context, and use segment profiles to design a measurable retention pilot.
The scenario calculator assumes proportional channel-level sales and cost changes
and excludes overhead, capacity constraints and demand elasticity.
"""


def run(output):
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as temporary:
        staging = Path(temporary)
        generate(staging)
        load(staging, staging / "retail.sqlite")
        metrics, forecast_frame = analyze(staging / "retail.sqlite",
                                          staging / "injected_anomalies.csv", staging)
        (staging / "executive_report.md").write_text(report(metrics, forecast_frame), encoding="utf-8")
        for file in staging.iterdir():
            os.replace(file, output / file.name)
    return metrics


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "outputs")
    args = parser.parse_args()
    print(json.dumps(run(args.output.resolve()), indent=2))
