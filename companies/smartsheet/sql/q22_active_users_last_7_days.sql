-- # Q22. Distinct users who logged in during the last 7 days
-- topic: SQL · date arithmetic, DISTINCT
-- source: DataLemur "Smartsheet SQL interview questions" — company-themed practice, not a candidate report
-- check: unordered
-- ref: Employees who joined in the last 30 days | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_2.html#12-write-a-query-to-find-all-employees-who-joined-in-the-last-30-days
--
-- ## Question
-- `user_activity(activity_id, user_id, activity_date, action_type)` (seed name `login_activity`)
-- logs each login. Count the distinct users who **logged in** during the last 7 days, not counting
-- today. Return `active_users`.
--
-- ## Approach
-- Filter `action_type = 'login'` (logouts aren't activity here), then a half-open window
-- `[today - 7, today)` on the timestamp — not `BETWEEN`, which would include all of today.
-- In production `today` is `CURRENT_DATE`; the solution pins it to 2022-08-19 so the seed data
-- gives a stable answer: logins on 08-14, 08-17 and 08-18 by 3894, 6002 and 4501 → **3**
-- (6002's 08-18 row is a logout; 7777 logged in today).
-- @solution
WITH params AS (SELECT DATE '2022-08-19' AS today)  -- use CURRENT_DATE in real life
SELECT COUNT(DISTINCT a.user_id) AS active_users
FROM login_activity a, params p
WHERE a.action_type = 'login'
  AND a.activity_date >= p.today - 7
  AND a.activity_date <  p.today;
