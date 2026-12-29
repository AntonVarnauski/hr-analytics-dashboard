# Workforce data model

[Live dashboard](https://antonvarnauski.github.io/hr-analytics-dashboard/) · [README](README.md)

## Data flow

```text
prepare.py  →  employment  ×  calendar  →  workforce_monthly
                                              ├── analysis.sql → department CSV
                                              └── index.html   → filters & charts
```

The Python script builds an in-memory SQLite database. Only aggregate values reach the static page. The SQL report and the browser independently roll up the same monthly counts.

## Employment

One record per simulated employee, with a single employment spell. The fixed seed is 9301. The model starts with 1,268 employees and adds 275 hires in 2025.

| Column | Meaning |
| --- | --- |
| person_id | Unique integer assigned in creation order |
| department | One of six fixed departments |
| region | EMEA, Americas or Asia Pacific |
| hire_month | 0 for opening staff, 1–12 for new hires |
| exit_month | Last month of employment, or NULL if still active at year-end |

An employee leaving in March counts in March opening headcount and exits, but not in March closing headcount. A March hire counts in March closing headcount. There are no transfers, rehires or same-month hires and exits. The model has no individual names, compensation or exit reasons.

## Monthly facts

The [monthly view](model.sql) has a unique grain of **month × department × region**. Twelve months × six departments × three regions give 216 rows. Each row is embedded as an ordered array of month, department, region, opening, hires, exits and closing. The browser maps months 1–12 to indexes 0–11.

| Measure | Across teams and regions | Across months |
| --- | --- | --- |
| Opening | Sum | First month only |
| Hires and exits | Sum | Sum |
| Closing | Sum | Last month only |
| Exposure | Sum | Average of monthly midpoints |
| Turnover | Recalculate | Recalculate without annualizing |

Monthly exposure is (opening + closing) / 2. Period turnover is 100 × total exits / mean monthly exposure. An empty denominator returns NULL and displays as an em dash. The approximation does not account for exact days worked.

## Comparison and checks

The [report query](analysis.sql) filters by inclusive month bounds and optional region, then ranks departments. The benchmark divides pooled exits by pooled average headcount. It includes the selected team. The gap is the department rate less the benchmark in percentage points, before rounding. Do not compare a quarterly rate directly with a full-year rate.

Run `python3 prepare.py --check` to validate the calendar, monthly balance, continuity, closing populations and turnover against the employment records. It covers five periods × four geographical scopes × seven team scopes and checks the published data against a fresh build.
