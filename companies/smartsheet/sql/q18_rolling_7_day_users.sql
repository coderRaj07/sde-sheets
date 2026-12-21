-- # Q18. Daily unique users and a rolling 7-day ranking
-- topic: SQL · window frames, RANK
-- source: DataLemur "Smartsheet SQL interview questions" — company-themed practice, not a candidate report
-- check: ordered
-- ref: Rolling average for the past 7 days | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_2.html#6-write-a-query-to-calculate-the-rolling-average-of-sales-for-the-past-7-days
-- ref: Moving average of the last 7 days per product | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_4.html#-16-moving-average-of-last-7-days-per-product
-- ref: Window functions explained | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_2.html#5-explain-the-purpose-of-window-functions-and-give-an-example
--
-- ## Question
-- From `user_activity(activity_date, user_id)` (seed name `daily_activity`), return for each day
-- `activity_date`, `unique_users` (distinct users that day) and `rolling_7day_users` (distinct
-- users over that day and the 6 days before), then rank the days by the rolling number
-- (`rank_by_rolling_7day_users`, highest first). Order by activity_date.
--
-- ## Approach
-- Two traps worth saying out loud:
-- * `ROWS BETWEEN 6 PRECEDING` counts **rows**, not days. If a day has no activity the frame
--   reaches back too far. Use `RANGE BETWEEN INTERVAL '6 days' PRECEDING AND CURRENT ROW` on a
--   date, or join against a calendar.
-- * Summing daily distinct counts double-counts a user active on several days. The rolling
--   **distinct** count needs a self-join over the 7-day window (window functions can't do
--   `COUNT(DISTINCT)` in Postgres).
-- @solution
WITH days AS (
  SELECT activity_date, COUNT(DISTINCT user_id) AS unique_users
  FROM daily_activity
  GROUP BY activity_date
), rolling AS (
  SELECT d.activity_date, d.unique_users, COUNT(DISTINCT a.user_id) AS rolling_7day_users
  FROM days d
  JOIN daily_activity a
    ON a.activity_date BETWEEN d.activity_date - 6 AND d.activity_date
  GROUP BY d.activity_date, d.unique_users
)
SELECT activity_date, unique_users, rolling_7day_users,
       RANK() OVER (ORDER BY rolling_7day_users DESC) AS rank_by_rolling_7day_users
FROM rolling
ORDER BY activity_date;
