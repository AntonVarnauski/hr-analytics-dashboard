-- SQLite. Month 1 = January 2025. Hire month 0 = active at opening.
CREATE TABLE employment (
    person_id INTEGER PRIMARY KEY,
    department TEXT NOT NULL,
    region TEXT NOT NULL,
    hire_month INTEGER NOT NULL CHECK (hire_month BETWEEN 0 AND 12),
    exit_month INTEGER CHECK (exit_month BETWEEN 1 AND 12 AND exit_month > hire_month)
);

-- A complete calendar preserves exposure in months with no events.
CREATE VIEW workforce_monthly AS
WITH RECURSIVE calendar(m) AS (
    SELECT 1 UNION ALL SELECT m + 1 FROM calendar WHERE m < 12
),
counts AS (
    SELECT m AS month, department, region,
           SUM(hire_month < m AND (exit_month IS NULL OR exit_month >= m)) AS opening,
           SUM(hire_month = m) AS hires,
           COUNT(CASE WHEN exit_month = m THEN 1 END) AS exits,
           SUM(hire_month <= m AND (exit_month IS NULL OR exit_month > m)) AS closing
    FROM calendar CROSS JOIN employment
    GROUP BY m, department, region
)
SELECT *, (opening + closing) / 2.0 AS exposure
FROM counts;
