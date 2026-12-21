-- # Q9. Find subscription overlaps
-- topic: SQL · date ranges, self join
-- source: Interview Query question bank (listed in the Smartsheet question collection) ("Subscription Overlap")
-- check: ordered
-- ref: Joins (inner, outer, cross, self) | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_1.html#-%F0%9D%97%9D%F0%9D%97%BC%F0%9D%97%B6%F0%9D%97%BB%F0%9D%98%80-%F0%9D%97%9C%F0%9D%97%BB%F0%9D%97%BB%F0%9D%97%B2%F0%9D%97%BF-%F0%9D%97%A2%F0%9D%98%82%F0%9D%98%81%F0%9D%97%B2%F0%9D%97%BF-%F0%9D%97%96%F0%9D%97%BF%F0%9D%97%BC%F0%9D%98%80%F0%9D%98%80-%F0%9D%97%A6%F0%9D%97%B2%F0%9D%97%B9%F0%9D%97%B3
-- ref: Self join example: employees earning more than managers | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_4.html#-3-identify-employees-who-earn-more-than-their-managers
--
-- ## Question
-- "Given a table of product subscriptions with a subscription start date and end date for each
-- user, write a query that returns true or false whether or not each user has a subscription date
-- range that overlaps with any other completed subscription."
-- Table `subscriptions(user_id, start_date, end_date)`; `end_date` is NULL while a subscription is
-- still running, so it isn't **completed**. Return `user_id`, `overlap`, ordered by user_id.
--
-- ## Approach
-- Two ranges [s1, e1] and [s2, e2] overlap **iff** `s1 <= e2 AND s2 <= e1`. Self-LEFT JOIN each
-- user to the **other completed** subscriptions (`b.end_date IS NOT NULL`) on that condition. The
-- user's own range may be open (NULL end = still running), so treat a NULL end as "no upper bound".
-- Expected: 1 true, 2 true, 3 true, 4 false (it only meets user 5, who isn't completed),
-- 5 true (it overlaps user 4's completed range).
-- @solution
SELECT a.user_id,
       COUNT(b.user_id) > 0 AS overlap
FROM subscriptions a
LEFT JOIN subscriptions b
  ON a.user_id <> b.user_id
 AND b.end_date IS NOT NULL
 AND a.start_date <= b.end_date
 AND b.start_date <= COALESCE(a.end_date, 'infinity'::date)
GROUP BY a.user_id
ORDER BY a.user_id;
-- @alt
SELECT a.user_id,
       EXISTS (SELECT 1 FROM subscriptions b
               WHERE b.user_id <> a.user_id AND b.end_date IS NOT NULL
                 AND daterange(a.start_date, a.end_date, '[]') && daterange(b.start_date, b.end_date, '[]')) AS overlap
FROM subscriptions a
ORDER BY a.user_id;
