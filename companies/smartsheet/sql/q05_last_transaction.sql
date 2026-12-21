-- # Q5. Find the last transaction of each day
-- topic: SQL · sorting, window functions, DISTINCT ON
-- source: Interview Query question bank (listed in the Smartsheet question collection)
-- check: ordered
-- ref: Window functions | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_1.html#-%F0%9D%97%AA%F0%9D%97%B6%F0%9D%97%BB%F0%9D%97%B1%F0%9D%97%BC%F0%9D%98%84-%F0%9D%97%99%F0%9D%98%82%F0%9D%97%BB%F0%9D%97%B0%F0%9D%98%81%F0%9D%97%B6%F0%9D%97%BC%F0%9D%97%BB%F0%9D%98%80
-- ref: First and last occurrence per user | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_4.html#-17-first-and-last-occurrence-of-each-event-per-user
-- ref: First order per customer (handle ties) | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_4.html#-8-first-order-per-customer-handle-ties
--
-- ## Question
-- Table `bank_transactions(id, created_at, transaction_value)`.
-- "Get the last transaction for each day. The output should include the id of the transaction,
-- datetime of the transaction, and the transaction amount. Order the transactions by datetime."
--
-- ## Approach
-- "Last row per group" = rank rows per day by time descending and keep rank 1.
-- Partition by `created_at::date`. Break ties on equal timestamps with `id DESC`
-- so the answer is deterministic. Postgres also has `DISTINCT ON`, which is
-- shorter; mention both and that `DISTINCT ON` is Postgres-only.
-- Expected: ids 2, 5, 6.
-- @solution
SELECT id, created_at, transaction_value
FROM (
  SELECT *, ROW_NUMBER() OVER (
           PARTITION BY created_at::date
           ORDER BY created_at DESC, id DESC) AS rn
  FROM bank_transactions
) t
WHERE rn = 1
ORDER BY created_at;
-- @alt
SELECT DISTINCT ON (created_at::date) id, created_at, transaction_value
FROM bank_transactions
ORDER BY created_at::date, created_at DESC, id DESC;
