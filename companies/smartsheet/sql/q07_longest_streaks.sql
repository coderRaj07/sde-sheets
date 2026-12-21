-- # Q7. Top five users with the longest continuous streak
-- topic: SQL · window functions, gaps and islands
-- source: Interview Query question bank (listed in the Smartsheet question collection) ("Longest Streak Users")
-- check: ordered
-- ref: Users with at least 3-day login streaks | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_4.html#-5-identify-users-with-at-least-3-day-login-streaks
-- ref: Find gaps in a sequence | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_2.html#18-write-a-query-to-find-gaps-in-a-sequence-of-numbers
-- ref: Window functions | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_1.html#-%F0%9D%97%AA%F0%9D%97%B6%F0%9D%97%BB%F0%9D%97%B1%F0%9D%97%BC%F0%9D%98%84-%F0%9D%97%99%F0%9D%98%82%F0%9D%97%BB%F0%9D%97%B0%F0%9D%98%81%F0%9D%97%B6%F0%9D%97%BC%F0%9D%97%BB%F0%9D%98%80
--
-- ## Question
-- "Given a table with event logs, find the top five users with the longest continuous streak of
-- visiting the platform." A streak counts when the user visits at least once per day on
-- consecutive days. Table `events(user_id, created_at, url)`.
-- Return `user_id`, `streak_length`, longest first (ties by user_id).
--
-- ## Approach — gaps and islands
-- 1. One row per user per day (`DISTINCT created_at::date`) — several visits a day count once.
-- 2. `day - ROW_NUMBER()` is constant inside a run of consecutive days, so it labels each island.
-- 3. Count days per (user, island), take each user's longest, rank, keep five.
-- Ask about ties at 5th place; `RANK() ... <= 5` would keep all tied users.
-- Expected: 2 → 5, 6 → 4, 1 → 3, 3 → 2, then 4 and 5 tie at 1 (user 4 wins the tie-break).
-- @solution
WITH days AS (
  SELECT DISTINCT user_id, created_at::date AS d FROM events
), islands AS (
  SELECT user_id, d,
         d - (ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY d))::int AS grp
  FROM days
), streaks AS (
  SELECT user_id, COUNT(*) AS streak_length
  FROM islands
  GROUP BY user_id, grp
)
SELECT user_id, MAX(streak_length) AS streak_length
FROM streaks
GROUP BY user_id
ORDER BY streak_length DESC, user_id
LIMIT 5;
