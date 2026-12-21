-- # Q19. Average subscription upgrades per month, by subscription type
-- topic: SQL · two-level aggregation
-- source: DataLemur "Smartsheet SQL interview questions" — company-themed practice, not a candidate report
-- check: ordered
-- ref: Aggregate functions | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_1.html#-aggregate-functions
-- ref: Pivot monthly sales data | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_4.html#-15-pivot-monthly-sales-data
--
-- ## Question
-- `subscriptions(subscription_id, user_id, upgrade_date, subscription_type)` (seed name
-- `plan_subscriptions`): each row is a new subscription or an upgrade. For each calendar month
-- (1–12) and subscription type, return the average number of upgrades in that month across the
-- years that have data: `month`, `subscription_type`, `avg_upgrades`.
--
-- ## Approach
-- Average of counts = aggregate twice. First count upgrades per (year, month, type), then average
-- those counts per (month, type). Decide with the interviewer whether a year with zero upgrades in
-- that month counts as a 0 (then divide by the number of years instead of using AVG). DataLemur's
-- own answer divides by (max year − min year), which is 0 when all rows share one year — a bug
-- worth pointing out.
-- @solution
WITH per_month AS (
  SELECT EXTRACT(YEAR FROM upgrade_date) AS yr,
         EXTRACT(MONTH FROM upgrade_date)::int AS month,
         subscription_type,
         COUNT(*) AS upgrades
  FROM plan_subscriptions
  GROUP BY 1, 2, 3
)
SELECT month, subscription_type, ROUND(AVG(upgrades), 2) AS avg_upgrades
FROM per_month
GROUP BY month, subscription_type
ORDER BY month, subscription_type;
