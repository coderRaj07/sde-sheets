-- # Q14. Understand the size of joins
-- topic: SQL · join cardinality, NULL keys
-- source: Smartsheet Software Engineer question collection (Interview Query)
-- check: unordered
-- ref: INNER vs LEFT vs RIGHT JOIN | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_2.html#1-what-is-the-difference-between-inner-join-left-join-and-right-join
-- ref: Joins (inner, outer, cross, self) | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_1.html#-%F0%9D%97%9D%F0%9D%97%BC%F0%9D%97%B6%F0%9D%97%BB%F0%9D%98%80-%F0%9D%97%9C%F0%9D%97%BB%F0%9D%97%BB%F0%9D%97%B2%F0%9D%97%BF-%F0%9D%97%A2%F0%9D%98%82%F0%9D%98%81%F0%9D%97%B2%F0%9D%97%BF-%F0%9D%97%96%F0%9D%97%BF%F0%9D%97%BC%F0%9D%98%80%F0%9D%98%80-%F0%9D%97%A6%F0%9D%97%B2%F0%9D%97%B9%F0%9D%97%B3
--
-- ## Question
-- `t_a(k)` = 1, 1, 2, 3, NULL (5 rows) and `t_b(k)` = 1, 1, 1, 2, 4, NULL (6 rows).
-- How many rows do INNER, LEFT, RIGHT, FULL OUTER and CROSS joins on `k` return?
-- Write one query that returns `join_type` and `row_count`.
-- Interview form: "A has 1,000 rows and B has 50 — what is the min and max size of
-- A LEFT JOIN B?" → min 1,000 (no matches), max 50,000 (every row matches all of B).
--
-- ## Approach
-- Rows multiply per key: key 1 → 2 × 3 = 6, key 2 → 1 × 1 = 1. NULL never equals
-- NULL, so NULL keys never match.
-- * INNER = 6 + 1 = **7**
-- * LEFT  = 7 + unmatched A (3, NULL) = **9**
-- * RIGHT = 7 + unmatched B (4, NULL) = **9**
-- * FULL  = 7 + 2 + 2 = **11**
-- * CROSS = 5 × 6 = **30**
-- @solution
SELECT 'inner' AS join_type, COUNT(*) AS row_count FROM t_a a JOIN t_b b ON a.k = b.k
UNION ALL SELECT 'left',  COUNT(*) FROM t_a a LEFT  JOIN t_b b ON a.k = b.k
UNION ALL SELECT 'right', COUNT(*) FROM t_a a RIGHT JOIN t_b b ON a.k = b.k
UNION ALL SELECT 'full',  COUNT(*) FROM t_a a FULL  JOIN t_b b ON a.k = b.k
UNION ALL SELECT 'cross', COUNT(*) FROM t_a CROSS JOIN t_b;
