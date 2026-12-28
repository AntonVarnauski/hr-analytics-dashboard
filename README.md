# HR Analytics Dashboard

An interactive portfolio project by [Anton Varnauski](https://www.linkedin.com/in/anton-varnauski/).

![Workforce metrics and monthly turnover](preview.png)

Explore headcount, hiring and turnover across six departments and three regions in 2025. All records are synthetic and generated locally from a fixed seed.

## Explore the dashboard

Select a quarter and region, then choose a department in the table. The turnover benchmark keeps all departments in the same period and region. Select a metric to plot its monthly values or export the filtered totals as CSV.

## Methodology

- Closing headcount = opening headcount + hires − exits.
- Period turnover = exits divided by the mean of monthly average headcounts. Each monthly average is the midpoint between opening and closing headcount. Rates are not annualized.
- The model excludes internal transfers and rehires.

Open `index.html` in a browser to run locally. Built with HTML, CSS, JavaScript and SVG. No dependencies or build step.
