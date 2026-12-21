-- # Q15. Find upsell transactions
-- topic: SQL · analytics, first event per user
-- source: Interview Query question bank (listed in the Smartsheet question collection)
-- check: unordered
-- ref: First order per customer (handle ties) | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_4.html#-8-first-order-per-customer-handle-ties
-- ref: Ordered in consecutive months but not the third | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_4.html#-18-users-who-ordered-in-two-consecutive-months-but-not-the-third
-- ref: Window functions | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_1.html#-%F0%9D%97%AA%F0%9D%97%B6%F0%9D%97%BB%F0%9D%97%B1%F0%9D%97%BC%F0%9D%98%84-%F0%9D%97%99%F0%9D%98%82%F0%9D%97%BB%F0%9D%97%B0%F0%9D%98%81%F0%9D%97%B6%F0%9D%97%BC%F0%9D%97%BB%F0%9D%98%80
--
-- ## Question
-- Table `transactions(id, user_id, product_id, quantity, created_at)`.
-- An upsell is a purchase made on a **later day** than the user's first purchase
-- day; extra purchases on the first day do not count.
-- "Count the number of customers that were upsold" — bought more products after their first
-- purchase, where purchases on the same day as the first don't count.
-- Return `num_of_upsold_users`.
--
-- ## Approach
-- Find each user's first purchase **date** (`MIN(created_at::date)` or
-- `DENSE_RANK` over the date), then count users with a purchase on any other date.
-- Equivalent and shorter: users with more than one distinct purchase date.
-- Expected: users 1, 2, 4 → **3**.
-- @solution
SELECT COUNT(*) AS num_of_upsold_users
FROM (
  SELECT user_id
  FROM transactions
  GROUP BY user_id
  HAVING COUNT(DISTINCT created_at::date) > 1
) upsold;
-- @alt
-- Window version: rank purchase days per user; anything ranked > 1 is an upsell.
SELECT COUNT(DISTINCT user_id) AS num_of_upsold_users
FROM (
  SELECT user_id,
         DENSE_RANK() OVER (PARTITION BY user_id ORDER BY created_at::date) AS day_rank
  FROM transactions
) t
WHERE day_rank > 1;
