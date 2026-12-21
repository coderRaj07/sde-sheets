-- # Q14. Size of joins
-- topic: SQL · join cardinality, CTE
-- source: Interview Query question bank (listed in the Smartsheet question collection) ("Size of Joins")
-- check: unordered
-- ref: INNER vs LEFT vs RIGHT JOIN | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_2.html#1-what-is-the-difference-between-inner-join-left-join-and-right-join
-- ref: Joins (inner, outer, cross, self) | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_1.html#-%F0%9D%97%9D%F0%9D%97%BC%F0%9D%97%B6%F0%9D%97%BB%F0%9D%98%80-%F0%9D%97%9C%F0%9D%97%BB%F0%9D%97%BB%F0%9D%97%B2%F0%9D%97%BF-%F0%9D%97%A2%F0%9D%98%82%F0%9D%98%81%F0%9D%97%B2%F0%9D%97%BF-%F0%9D%97%96%F0%9D%97%BF%F0%9D%97%BC%F0%9D%98%80%F0%9D%98%80-%F0%9D%97%A6%F0%9D%97%B2%F0%9D%97%B9%F0%9D%97%B3
-- ref: Common table expressions | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_1.html#-%F0%9D%97%96%F0%9D%97%BC%F0%9D%97%BA%F0%9D%97%BA%F0%9D%97%BC%F0%9D%97%BB-%F0%9D%97%A7%F0%9D%97%AE%F0%9D%97%AF%F0%9D%97%B9%F0%9D%97%B2-%F0%9D%97%98%F0%9D%98%85%F0%9D%97%BD%F0%9D%97%BF%F0%9D%97%B2%F0%9D%98%80%F0%9D%98%80%F0%9D%97%B6%F0%9D%97%BC%F0%9D%97%BB%F0%9D%98%80-%F0%9D%97%96%F0%9D%97%A7%F0%9D%97%98
--
-- ## Question
-- A company runs N online ads. Table `ads(id, name, cost)` holds all of them, ranked by
-- popularity through `id` (lower id = more popular).
-- Create a subquery or CTE named `top_ads` with the top 3 ads by popularity. Then return how many
-- rows `ads` INNER JOIN, LEFT JOIN, RIGHT JOIN and CROSS JOIN `top_ads` produce, as `join_type`
-- ('inner_join', 'left_join', 'right_join', 'cross_join') and `number_of_rows`.
--
-- ## Approach
-- `id` is unique, so each ad matches at most one top ad:
-- * INNER = **3** (only the three top ads match)
-- * LEFT = **N** (every ad, matched or not; here 10)
-- * RIGHT = **3** (every top ad has a match)
-- * CROSS = **3N** (every pair; here 30)
-- Follow-up the interviewer may ask: what changes if the join key isn't unique? Rows multiply per
-- key (2 copies × 3 copies = 6 rows), and NULL keys never match each other.
-- @solution
WITH top_ads AS (
  SELECT * FROM ads ORDER BY id LIMIT 3
)
SELECT 'inner_join' AS join_type, COUNT(*) AS number_of_rows FROM ads a JOIN top_ads t ON a.id = t.id
UNION ALL SELECT 'left_join',  COUNT(*) FROM ads a LEFT  JOIN top_ads t ON a.id = t.id
UNION ALL SELECT 'right_join', COUNT(*) FROM ads a RIGHT JOIN top_ads t ON a.id = t.id
UNION ALL SELECT 'cross_join', COUNT(*) FROM ads a CROSS JOIN top_ads t;
-- @alt
-- Non-unique keys: t_a(k) = 1,1,2,3,NULL and t_b(k) = 1,1,1,2,4,NULL.
-- INNER 7 (2x3 + 1x1), LEFT 9, RIGHT 9, FULL 11, CROSS 30.
SELECT 'inner' AS join_type, COUNT(*) AS row_count FROM t_a a JOIN t_b b ON a.k = b.k
UNION ALL SELECT 'left',  COUNT(*) FROM t_a a LEFT  JOIN t_b b ON a.k = b.k
UNION ALL SELECT 'right', COUNT(*) FROM t_a a RIGHT JOIN t_b b ON a.k = b.k
UNION ALL SELECT 'full',  COUNT(*) FROM t_a a FULL  JOIN t_b b ON a.k = b.k
UNION ALL SELECT 'cross', COUNT(*) FROM t_a CROSS JOIN t_b;
