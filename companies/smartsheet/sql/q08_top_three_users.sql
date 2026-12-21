-- # Q8. Top 3 users by downloads each day
-- topic: SQL · RANK window function, per-day ranking
-- source: Interview Query question bank (listed in the Smartsheet question collection) ("Top 3 Users")
-- check: ordered
-- ref: Window functions | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_1.html#-%F0%9D%97%AA%F0%9D%97%B6%F0%9D%97%BB%F0%9D%97%B1%F0%9D%97%BC%F0%9D%98%84-%F0%9D%97%99%F0%9D%98%82%F0%9D%97%BB%F0%9D%97%B0%F0%9D%98%81%F0%9D%97%B6%F0%9D%97%BC%F0%9D%97%BB%F0%9D%98%80
-- ref: Top 3 orders per customer (window function) | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_4.html#-13-top-3-orders-per-customer-by-value-using-window-function
-- ref: Top N customers by purchase amount | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_4.html#-4-find-top-n-customers-by-purchase-amount-remove-duplicates
--
-- ## Question
-- A file-hosting company records daily downloads per user in
-- `download_facts(user_id, date, downloads)`. Using the `RANK` window function, show the top three
-- users by downloads **each day**. Return `date`, `user_id`, `downloads`, `daily_rank`, ordered by
-- date and then by daily_rank (ties by user_id).
--
-- ## Approach
-- `RANK() OVER (PARTITION BY date ORDER BY downloads DESC)` restarts the ranking every day; keep
-- rank ≤ 3 in an outer query (window functions can't go in WHERE). Say what RANK does with ties:
-- users 2 and 3 both have 30 downloads on 2020-08-24, so both are rank 1 and the next is rank 3.
-- DENSE_RANK would give 1, 1, 2 and could return more than three rows; ROW_NUMBER exactly three.
-- @solution
SELECT date, user_id, downloads, daily_rank
FROM (
  SELECT date, user_id, downloads,
         RANK() OVER (PARTITION BY date ORDER BY downloads DESC) AS daily_rank
  FROM download_facts
) ranked
WHERE daily_rank <= 3
ORDER BY date, daily_rank, user_id;
