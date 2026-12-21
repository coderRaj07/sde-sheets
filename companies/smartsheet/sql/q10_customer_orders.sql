-- # Q10. Find customer orders
-- topic: SQL · joins, conditional aggregation
-- source: Interview Query question bank (listed in the Smartsheet question collection)
-- check: unordered
-- ref: Users with ≥ 5 transactions in a month | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_2.html#9-write-a-query-to-extract-users-who-performed-at-least-5-transactions-in-a-month
-- ref: Customers with transactions in every month of a year | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_4.html#-10-customers-who-made-transactions-in-every-month-of-a-year
-- ref: WHERE vs HAVING | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_2.html#8-explain-how-having-differs-from-where-with-examples
--
-- ## Question
-- Tables `users(id, name, ...)` and `transactions(id, user_id, ..., created_at)`.
-- "Identify customers who placed more than three transactions each in both 2019 and 2020."
-- Return their names.
--
-- ## Approach
-- One pass with conditional aggregation: count 2019 and 2020 orders per user with
-- `COUNT(*) FILTER (WHERE ...)` (or `SUM(CASE WHEN ... THEN 1 ELSE 0 END)` in
-- MySQL), then `HAVING` both counts > 3. Avoids joining two subqueries.
-- Expected: Amit.
-- @solution
SELECT u.name AS customer_name
FROM users u
JOIN transactions t ON t.user_id = u.id
GROUP BY u.id, u.name
HAVING COUNT(*) FILTER (WHERE t.created_at >= '2019-01-01' AND t.created_at < '2020-01-01') > 3
   AND COUNT(*) FILTER (WHERE t.created_at >= '2020-01-01' AND t.created_at < '2021-01-01') > 3;
