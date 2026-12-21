-- # Q16. Find bigrams
-- topic: String processing · Python + SQL (LEAD)
-- source: Smartsheet Software Engineer guide on Interview Query ("Find Bigrams" — a Python question)
-- check: ordered
-- ref: Split a single column into multiple columns | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_2.html#23-how-can-you-split-a-single-column-into-multiple-columns-in-sql
-- ref: Window functions (LEAD/LAG) | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_1.html#-%F0%9D%97%AA%F0%9D%97%B6%F0%9D%97%BB%F0%9D%97%B1%F0%9D%97%BC%F0%9D%98%84-%F0%9D%97%99%F0%9D%98%82%F0%9D%97%BB%F0%9D%97%B0%F0%9D%98%81%F0%9D%97%B6%F0%9D%97%BC%F0%9D%97%BB%F0%9D%98%80
--
-- ## Question
-- "Write a function find_bigrams that takes a sentence or paragraph of strings and returns a list
-- of all its bigrams in order." A bigram is a pair of consecutive words. Interview Query's
-- example lower-cases the words and keeps punctuation attached:
-- "Have free hours and love children? Drive kids to school, ..." →
-- [("have","free"), ("free","hours"), ("hours","and"), ("and","love"), ("love","children?"),
--  ("children?","drive"), ...]
-- SQL version: table `passages(id, body)` → `passage_id`, `pos`, `bigram`.
--
-- ## Approach
-- Python: split on whitespace, `zip(words, words[1:])`.
-- SQL: split each passage into words **with their position**
-- (`regexp_split_to_table ... WITH ORDINALITY` via `unnest`), then
-- `LEAD(word) OVER (PARTITION BY id ORDER BY pos)` pairs each word with the next;
-- drop the last word of each passage (its LEAD is NULL).
-- Follow-up: count the most frequent bigrams across all passages → GROUP BY bigram.
-- @solution
WITH words AS (
  SELECT p.id AS passage_id, w.pos, lower(w.word) AS word
  FROM passages p,
       unnest(regexp_split_to_array(trim(p.body), '\s+')) WITH ORDINALITY AS w(word, pos)
), pairs AS (
  SELECT passage_id, pos, word,
         LEAD(word) OVER (PARTITION BY passage_id ORDER BY pos) AS next_word
  FROM words
)
SELECT passage_id, pos, word || ' ' || next_word AS bigram
FROM pairs
WHERE next_word IS NOT NULL
ORDER BY passage_id, pos;
