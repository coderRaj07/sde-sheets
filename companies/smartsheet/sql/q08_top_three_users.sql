-- # Q8. Find the top three users
-- topic: SQL · ranking, ties
-- source: Smartsheet Software Engineer question collection (Interview Query)
-- check: ordered
-- ref: Top N customers by purchase amount | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_4.html#-4-find-top-n-customers-by-purchase-amount-remove-duplicates
-- ref: Window functions | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_1.html#-%F0%9D%97%AA%F0%9D%97%B6%F0%9D%97%BB%F0%9D%97%B1%F0%9D%97%BC%F0%9D%98%84-%F0%9D%97%99%F0%9D%98%82%F0%9D%97%BB%F0%9D%97%B0%F0%9D%98%81%F0%9D%97%B6%F0%9D%97%BC%F0%9D%97%BB%F0%9D%98%80
-- ref: Common table expressions | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_1.html#-%F0%9D%97%96%F0%9D%97%BC%F0%9D%97%BA%F0%9D%97%BA%F0%9D%97%BC%F0%9D%97%BB-%F0%9D%97%A7%F0%9D%97%AE%F0%9D%97%AF%F0%9D%97%B9%F0%9D%97%B2-%F0%9D%97%98%F0%9D%98%85%F0%9D%97%BD%F0%9D%97%BF%F0%9D%97%B2%F0%9D%98%80%F0%9D%98%80%F0%9D%97%B6%F0%9D%97%BC%F0%9D%97%BB%F0%9D%98%80-%F0%9D%97%96%F0%9D%97%A7%F0%9D%97%98
--
-- ## Question
-- The exact wording was not published. Standard form: using `users`,
-- `transactions` and `products`, return the top three users by total spend in
-- 2020 (`name`, `total_spend`, `rnk`). Users that tie share a rank and all of
-- them are returned. Order by rank, then name.
--
-- ## Approach
-- Aggregate spend per user in a CTE, then `DENSE_RANK() OVER (ORDER BY total DESC)`
-- and keep rank ≤ 3. Explain why `ORDER BY ... LIMIT 3` is wrong when the 3rd and
-- 4th users tie. Expected: Faiz 300 (1), Bela 205 (2), Amit 150 (3).
-- @solution
WITH spend AS (
  SELECT u.id, u.name, SUM(t.quantity * p.price) AS total_spend
  FROM users u
  JOIN transactions t ON t.user_id = u.id
  JOIN products p ON p.id = t.product_id
  WHERE t.created_at >= '2020-01-01' AND t.created_at < '2021-01-01'
  GROUP BY u.id, u.name
)
SELECT name, total_spend, rnk
FROM (SELECT *, DENSE_RANK() OVER (ORDER BY total_spend DESC) AS rnk FROM spend) r
WHERE rnk <= 3
ORDER BY rnk, name;
