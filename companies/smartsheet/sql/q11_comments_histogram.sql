-- # Q11. Generate a comments histogram
-- topic: SQL · aggregation of aggregates, LEFT JOIN zeros
-- source: Interview Query question bank (listed in the Smartsheet question collection)
-- check: ordered
-- ref: Users who never made a transaction (LEFT JOIN zeros) | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_2.html#14-write-a-query-to-find-users-who-have-never-made-a-transaction
-- ref: Aggregate functions | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_1.html#-aggregate-functions
-- ref: Common table expressions | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_1.html#-%F0%9D%97%96%F0%9D%97%BC%F0%9D%97%BA%F0%9D%97%BA%F0%9D%97%BC%F0%9D%97%BB-%F0%9D%97%A7%F0%9D%97%AE%F0%9D%97%AF%F0%9D%97%B9%F0%9D%97%B2-%F0%9D%97%98%F0%9D%98%85%F0%9D%97%BD%F0%9D%97%BF%F0%9D%97%B2%F0%9D%98%80%F0%9D%98%80%F0%9D%97%B6%F0%9D%97%BC%F0%9D%97%BB%F0%9D%98%80-%F0%9D%97%96%F0%9D%97%A7%F0%9D%97%98
--
-- ## Question
-- Tables `users(id, ...)` and `comments(id, user_id, body, created_at)`.
-- "Return a histogram of the number of comments per user in the month of January 2020. Assume bin
-- buckets class intervals of one." That is:
-- `comment_count` and `frequency` (number of users with that many comments).
-- Users with zero comments must be counted in the 0 bucket. Order by comment_count.
--
-- ## Approach
-- Step 1: comments per user — LEFT JOIN users to comments **with the date filter
-- in the ON clause** (putting it in WHERE turns the LEFT JOIN into an INNER JOIN
-- and loses the zero users). `COUNT(c.id)` counts only matched rows.
-- Step 2: group those counts. Expected: 0→2 (Divya, Esha), 1→2, 2→1, 3→1.
-- @solution
WITH per_user AS (
  SELECT u.id, COUNT(c.id) AS comment_count
  FROM users u
  LEFT JOIN comments c
    ON c.user_id = u.id
   AND c.created_at >= '2020-01-01' AND c.created_at < '2020-02-01'
  GROUP BY u.id
)
SELECT comment_count, COUNT(*) AS frequency
FROM per_user
GROUP BY comment_count
ORDER BY comment_count;
