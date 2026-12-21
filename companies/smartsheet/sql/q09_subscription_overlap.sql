-- # Q9. Find subscription overlaps
-- topic: SQL · date ranges, self join
-- source: Smartsheet Software Engineer question collection (Interview Query)
-- check: ordered
-- ref: Joins (inner, outer, cross, self) | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_1.html#-%F0%9D%97%9D%F0%9D%97%BC%F0%9D%97%B6%F0%9D%97%BB%F0%9D%98%80-%F0%9D%97%9C%F0%9D%97%BB%F0%9D%97%BB%F0%9D%97%B2%F0%9D%97%BF-%F0%9D%97%A2%F0%9D%98%82%F0%9D%98%81%F0%9D%97%B2%F0%9D%97%BF-%F0%9D%97%96%F0%9D%97%BF%F0%9D%97%BC%F0%9D%98%80%F0%9D%98%80-%F0%9D%97%A6%F0%9D%97%B2%F0%9D%97%B9%F0%9D%97%B3
-- ref: Self join example: employees earning more than managers | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_4.html#-3-identify-employees-who-earn-more-than-their-managers
--
-- ## Question
-- Table `subscriptions(user_id, start_date, end_date)` — one subscription per
-- user. For every user, return `user_id` and `overlap` (true/false): whether
-- their subscription overlaps any **other** user's subscription.
-- Order by user_id.
--
-- ## Approach
-- Two ranges [s1, e1] and [s2, e2] overlap **iff** `s1 <= e2 AND s2 <= e1`
-- (draw it: the only non-overlapping cases are "entirely before" and "entirely
-- after"). Self-LEFT JOIN on that condition with a different user and check
-- whether any match exists. Postgres alternative: `daterange(...) && daterange(...)`.
-- Expected: 1 true, 2 true, 3 true, 4 false.
-- @solution
SELECT a.user_id,
       COUNT(b.user_id) > 0 AS overlap
FROM subscriptions a
LEFT JOIN subscriptions b
  ON a.user_id <> b.user_id
 AND a.start_date <= b.end_date
 AND b.start_date <= a.end_date
GROUP BY a.user_id
ORDER BY a.user_id;
-- @alt
SELECT a.user_id,
       EXISTS (SELECT 1 FROM subscriptions b
               WHERE b.user_id <> a.user_id
                 AND daterange(a.start_date, a.end_date, '[]') && daterange(b.start_date, b.end_date, '[]')) AS overlap
FROM subscriptions a
ORDER BY a.user_id;
