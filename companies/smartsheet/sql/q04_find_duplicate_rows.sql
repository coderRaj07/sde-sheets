-- # Q4. Find duplicate rows
-- topic: SQL · GROUP BY, HAVING
-- source: Smartsheet Software Engineer question collection (Interview Query)
-- check: unordered
-- ref: Find duplicate rows in a dataset | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_2.html#3-write-a-query-to-find-duplicate-rows-in-a-dataset
-- ref: Duplicate emails (LeetCode 182) | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_3.html#-3-duplicate-emails-httpslnkdindjsyfs89
-- ref: Delete duplicates but keep one copy | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_4.html#-6-delete-duplicate-records-but-keep-one-copy
-- ref: WHERE vs HAVING | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_2.html#8-explain-how-having-differs-from-where-with-examples
--
-- ## Question
-- Table `contacts(id, name, email)`. A duplicate is a row whose (name, email)
-- appears more than once. Return each duplicated `name`, `email` and how many
-- times it appears (`occurrences`).
-- Follow-ups: list the ids of every duplicate row except the first; delete them.
--
-- ## Approach
-- Group by the columns that define "the same row" (never by the id) and keep
-- groups with `HAVING COUNT(*) > 1`. `HAVING` filters groups after aggregation;
-- `WHERE` filters rows before it.
-- For the follow-ups, `ROW_NUMBER() OVER (PARTITION BY name, email ORDER BY id)`
-- numbers the copies; everything with rn > 1 is an extra copy.
-- @solution
SELECT name, email, COUNT(*) AS occurrences
FROM contacts
GROUP BY name, email
HAVING COUNT(*) > 1;
-- @alt
-- Follow-up 1: ids of the extra copies (keep the lowest id).
SELECT id FROM (
  SELECT id, ROW_NUMBER() OVER (PARTITION BY name, email ORDER BY id) AS rn
  FROM contacts
) t WHERE rn > 1;
-- Follow-up 2: delete them (run inside a transaction and check the count first).
-- DELETE FROM contacts c USING contacts k
-- WHERE c.name = k.name AND c.email = k.email AND c.id > k.id;
