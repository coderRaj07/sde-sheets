-- # Q4. Find duplicate rows
-- topic: SQL · GROUP BY, HAVING
-- source: Interview Query question bank (listed in the Smartsheet question collection) ("Duplicate Rows")
-- check: unordered
-- ref: Find duplicate rows in a dataset | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_2.html#3-write-a-query-to-find-duplicate-rows-in-a-dataset
-- ref: Duplicate emails (LeetCode 182) | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_3.html#-3-duplicate-emails-httpslnkdindjsyfs89
-- ref: Delete duplicates but keep one copy | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_4.html#-6-delete-duplicate-records-but-keep-one-copy
-- ref: WHERE vs HAVING | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_2.html#8-explain-how-having-differs-from-where-with-examples
--
-- ## Question
-- Given a `users` table `(id INTEGER, name VARCHAR, created_at DATETIME)` that has no primary key,
-- write a query that returns only the duplicated rows. (The seed data calls it `user_rows`
-- because `users` is taken by other questions.)
-- Clarify: return each duplicated row once, or every copy? With a count? Below: each duplicated
-- row once with how many copies exist; the follow-up returns every extra copy.
--
-- ## Approach
-- Group by **every** column and keep groups with `HAVING COUNT(*) > 1`. `HAVING` filters groups
-- after aggregation, `WHERE` filters rows before it. To list or delete the extra copies, number
-- the copies with `ROW_NUMBER() OVER (PARTITION BY id, name, created_at)`; anything with rn > 1 is
-- an extra copy. Without a key column, Postgres can still delete them by `ctid`.
-- Expected: (1, Asha) × 3 and (2, Ben) × 2.
-- @solution
SELECT id, name, created_at, COUNT(*) AS copies
FROM user_rows
GROUP BY id, name, created_at
HAVING COUNT(*) > 1;
-- @alt
-- Every extra copy (all but the first of each duplicate group).
SELECT id, name, created_at
FROM (
  SELECT *, ROW_NUMBER() OVER (PARTITION BY id, name, created_at ORDER BY id) AS rn
  FROM user_rows
) t
WHERE rn > 1;
-- Delete the extras without a key (PostgreSQL physical row id):
-- DELETE FROM user_rows a USING user_rows b
-- WHERE a.ctid > b.ctid AND a.id = b.id AND a.name = b.name AND a.created_at = b.created_at;
