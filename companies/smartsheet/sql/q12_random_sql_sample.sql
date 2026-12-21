-- # Q12. Random SQL sample
-- topic: SQL · random sampling, performance
-- source: Interview Query question bank (listed in the Smartsheet question collection)
-- check: none
-- ref: Indexing and performance | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_1.html#-indexing-and-performance
-- ref: Efficient pagination in PostgreSQL | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_2.html#11-how-can-you-efficiently-paginate-query-results-in-postgresql
--
-- ## Question
-- (Interview Query's page could not be read; this is the standard form of the question.)
-- Given a table with 100 million rows (`events` here), select one random row
-- **efficiently**. Follow-up: a ~1% sample.
--
-- ## Approach
-- `ORDER BY random() LIMIT 1` is correct but sorts (or at least scans) every row:
-- O(n) work for one row — say this first, then improve:
-- 1. If there is a dense integer key: pick a random id in [min, max] and take the
--    first row with `id >= that` (index seek). Gaps bias the result slightly.
-- 2. `TABLESAMPLE SYSTEM (p)` picks random **pages** (fast, clustered);
--    `TABLESAMPLE BERNOULLI (p)` picks random **rows** (scans, but no sort).
-- 3. Use the planner's estimate (`pg_class.reltuples`) instead of `COUNT(*)` to
--    avoid a full count when computing a random OFFSET.
-- The result is random, so the page does not auto-check this one.
-- @solution
SELECT * FROM events ORDER BY random() LIMIT 1;
-- @alt
-- Bernoulli row sample (~1% of rows; on a tiny table it may return 0 rows).
SELECT * FROM events TABLESAMPLE BERNOULLI (1);
-- Random offset without sorting everything.
SELECT * FROM events
OFFSET floor(random() * (SELECT COUNT(*) FROM events))::int
LIMIT 1;
