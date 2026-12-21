-- # Q6. Monthly customer report
-- topic: SQL · aggregation, date functions
-- source: Interview Query question bank (listed in the Smartsheet question collection)
-- check: ordered
-- ref: Aggregate functions | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_1.html#-aggregate-functions
-- ref: Pivot monthly sales data | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_4.html#-15-pivot-monthly-sales-data
-- ref: Users with ≥ 5 transactions in a month | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_2.html#9-write-a-query-to-extract-users-who-performed-at-least-5-transactions-in-a-month
-- ref: Formatting dates with TO_CHAR | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_2.html#20-write-a-query-using-to_char-to-format-date
--
-- ## Question
-- Tables `users`, `transactions(id, user_id, product_id, quantity, created_at)`,
-- `products(id, name, price)`.
-- "Report the number of users, number of transactions placed and total order amount per month
-- in the year 2020." For each month of 2020 that has orders, return `month` (1–12),
-- `num_customers` (distinct buyers), `num_orders` and `order_amount`
-- (sum of quantity × price), ordered by month.
--
-- ## Approach
-- Join transactions to products for the price, filter to 2020 with a half-open
-- range (`>= '2020-01-01' AND < '2021-01-01'`, which can use an index on
-- `created_at`, unlike `EXTRACT(YEAR FROM created_at) = 2020`), group by month,
-- `COUNT(DISTINCT user_id)` for customers.
-- Follow-up: show months with zero orders → `generate_series(1,12)` LEFT JOIN.
-- @solution
SELECT EXTRACT(MONTH FROM t.created_at)::int AS month,
       COUNT(DISTINCT t.user_id)             AS num_customers,
       COUNT(*)                              AS num_orders,
       SUM(t.quantity * p.price)             AS order_amount
FROM transactions t
JOIN products p ON p.id = t.product_id
WHERE t.created_at >= '2020-01-01' AND t.created_at < '2021-01-01'
GROUP BY 1
ORDER BY 1;
