-- # Q17. Identify power users (May 2022)
-- topic: SQL · GROUP BY, HAVING, date filter
-- source: DataLemur "Smartsheet SQL interview questions" — company-themed practice, not a candidate report
-- check: unordered
-- ref: Users with ≥ 5 transactions in a month | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_2.html#9-write-a-query-to-extract-users-who-performed-at-least-5-transactions-in-a-month
-- ref: WHERE vs HAVING | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_2.html#8-explain-how-having-differs-from-where-with-examples
--
-- ## Question
-- Power users create 10 or more distinct projects in a month. Using `users(user_id, user_name)`
-- (seed name `sheet_users`) and `projects(project_id, user_id, creation_date)`, return the power
-- users for May 2022: `user_name`, `project_count`.
--
-- ## Approach
-- Join, filter to May 2022 with a half-open range (index-friendly, unlike `DATE_PART(...) = 5`),
-- group by user, `HAVING COUNT(DISTINCT project_id) >= 10`. Group by `user_id` too, not just the
-- name: two users can share a name. Expected: John Doe with 11.
-- @solution
SELECT u.user_name, COUNT(DISTINCT p.project_id) AS project_count
FROM sheet_users u
JOIN projects p ON p.user_id = u.user_id
WHERE p.creation_date >= '2022-05-01' AND p.creation_date < '2022-06-01'
GROUP BY u.user_id, u.user_name
HAVING COUNT(DISTINCT p.project_id) >= 10;
