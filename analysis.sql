-- Bind :first and :last to inclusive month numbers. NULL region selects all.
-- Pool departments before calculating the benchmark, even for one selected team.
WITH monthly AS (
    SELECT department, month,
           SUM(opening) AS opening, SUM(hires) AS hires, SUM(exits) AS exits,
           SUM(closing) AS closing, SUM(exposure) AS exposure
    FROM workforce_monthly
    WHERE month BETWEEN :first AND :last
      AND (:region IS NULL OR region = :region)
    GROUP BY department, month
),
period AS (
    SELECT department,
           MAX(CASE WHEN month = :first THEN opening END) AS opening,
           SUM(hires) AS hires, SUM(exits) AS exits,
           MAX(CASE WHEN month = :last THEN closing END) AS closing,
           AVG(exposure) AS avg_headcount
    FROM monthly
    GROUP BY department
),
rates AS (
    SELECT *, 100.0 * exits / NULLIF(avg_headcount, 0) AS turnover_pct,
           100.0 * SUM(exits) OVER () / NULLIF(SUM(avg_headcount) OVER (), 0) AS benchmark_pct
    FROM period
)
SELECT department, opening, hires, exits, closing, hires - exits AS net_change,
       turnover_pct, benchmark_pct, turnover_pct - benchmark_pct AS gap_pp,
       RANK() OVER (ORDER BY turnover_pct DESC) AS turnover_rank
FROM rates
ORDER BY turnover_rank, department;
