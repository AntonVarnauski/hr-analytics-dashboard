# HR Analytics Dashboard

**[Open the interactive dashboard](https://antonvarnauski.github.io/hr-analytics-dashboard/)** · [Data model](DATA_MODEL.md) · [SQL analysis](analysis.sql) · [Python pipeline](prepare.py)

[![HR dashboard with headcount, hires, exits and turnover](preview.png)](https://antonvarnauski.github.io/hr-analytics-dashboard/)

## Where is growth masking a retention problem?

The simulated company ended 2025 with **1,343 employees**, up 75. Sales moved in the opposite direction. Its 61 hires did not offset 83 exits, leaving the team 22 people smaller.

Sales turnover was **29.9%** versus **15.2%** company-wide. A manager could use the region and quarter filters to see where the gap is concentrated before reviewing exit reasons. These records are synthetic. Higher exit risk in Sales was deliberately modeled, and the dashboard cannot establish why people left.

## Explore the case

1. Select **Turnover** and click **Sales** in the department table.
2. Change the region or quarter. The benchmark includes all departments in that same region and period.
3. Switch to **Exits** and compare the monthly pattern with hiring. Export CSV downloads monthly totals for the current selection.

## Reproduce the analysis

From the repository root, run Python 3.9+ with SQLite 3.25+ and no third-party packages.

```sh
python3 prepare.py --check
python3 prepare.py --report FY
python3 prepare.py --report Q2 --region EMEA > q2-emea.csv
```

[Python](prepare.py) creates employment records in memory. [SQLite](model.sql) aggregates them into 216 monthly rows. The [ranking query](analysis.sql) computes pooled benchmarks and gaps in percentage points. The browser renders interactive SVG charts from the monthly aggregates.

Run `python3 prepare.py` after changing the simulation or SQL model to refresh the embedded data. Open `index.html` locally or commit the updated file to publish via GitHub Pages. The dashboard works offline.

Portfolio by [Anton Varnauski](https://www.linkedin.com/in/anton-varnauski/). No employer or personal workforce data is used.
