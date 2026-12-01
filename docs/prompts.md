# Analyst prompt library

Replace bracketed inputs and attach the necessary data before running a prompt.

| Task | Copy-ready prompt |
|---|---|
| Data intake | “Audit [files] at [expected grain]. Execute checks for schema, nulls, duplicate keys, invalid ranges and unexpected dates. Reconcile record counts after each transformation. Export a validation log and reproducible code.” |
| SQL and KPIs | “From [schema], build [KPIs] for [audience] at [grain] over [dates]. State denominators, exclusions and units. Verify join cardinality and reconcile totals to base tables. Return executed SQL and sample results.” |
| Exploratory analysis | “Explore [outcome] by [segments] across [period]. Show distributions, time trends and missingness. Report counts with each rate, describe outliers and export the summary tables with executable code.” |
| Statistical analysis | “Estimate [effect or association] for [comparison]. State the estimand, pairing, dependence and confounding assumptions. Report effect size and uncertainty. Run a sensitivity check and identify which assumptions affect interpretation.” |
| Forecasting | “Forecast [target] for [horizon] from [dated dataset]. Backtest a seasonal naïve baseline and a candidate model at matched horizons. Report MAE by fold, evaluation dates, limitations and assumptions behind prediction bands. Export forecasts with dates.” |
| Machine learning | “Train a model for [target] using [features]. Establish a baseline and choose a split compatible with [data generation]. Audit leakage and report held-out metrics, subgroup error, costs of mistakes and limitations.” |
| Unusual activity | “Find unusual [transactions] using only pre-decision features. Pick a threshold consistent with [review capacity]. Return a ranked review queue with evidence and examples. If labels exist, report precision and recall on held-out records.” |
| Segmentation | “Create customer groups for [decision] using [customer table]. Define RFM windows, transform skewed values, compare cluster counts and check stability. Provide segment profiles, IDs and a measurable pilot for each proposed action.” |
| ETL | “Build a repeatable pipeline from [source] to [database]. Validate schema and keys, handle failed batches safely and document retry behavior. Provide SQL, executable orchestration commands and reconciliation tests.” |
| Dashboard | “Build an interactive dashboard for [audience]. Include [filters], clarify which metrics they affect, document KPI definitions and verify filtered totals against SQL. Provide an accessible table or downloads for chart values.” |
| Simulation | “Model [decision] against [baseline], varying [inputs] over [ranges]. Define equations and fixed assumptions. Compute gross profit and delta for each scenario. Verify unchanged inputs return the baseline.” |
| Management brief | “Use [verified results] to write a one-page brief for [audience]. Include period, units, findings, evidence limitations and the next decision. Quantify changes from a named baseline and distinguish recommendations from measured impact.” |
