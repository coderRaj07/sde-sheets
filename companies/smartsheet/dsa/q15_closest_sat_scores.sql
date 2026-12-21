-- # Q15. Closest SAT Scores (SQL version)
-- topic: SQL · self join, tie-breaking
-- source: Smartsheet Software Engineer guide on Interview Query (the original is a SQL question)
-- check: ordered
-- ref: Joins (inner, outer, cross, self) | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_1.html#-%F0%9D%97%9D%F0%9D%97%BC%F0%9D%97%B6%F0%9D%97%BB%F0%9D%98%80-%F0%9D%97%9C%F0%9D%97%BB%F0%9D%97%BB%F0%9D%97%B2%F0%9D%97%BF-%F0%9D%97%A2%F0%9D%98%82%F0%9D%98%81%F0%9D%97%B2%F0%9D%97%BF-%F0%9D%97%96%F0%9D%97%BF%F0%9D%97%BC%F0%9D%98%80%F0%9D%98%80-%F0%9D%97%A6%F0%9D%97%B2%F0%9D%97%B9%F0%9D%97%B3
-- ref: Self join: employees earning more than managers (LeetCode 181) | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_3.html#-2-employees-earning--managers-httpsinkdindkqcfmzy
--
-- ## Question
-- Table `sat_scores(id, student, score)`. Return the two students whose scores
-- are closest (`one_student`, `other_student`, `score_diff`). If several pairs tie,
-- return the pair whose names come first alphabetically, lower name first.
--
-- ## Approach
-- Self join every pair once (`a.id < b.id` avoids (x,y) and (y,x)); order by the
-- absolute difference, then `LEAST`/`GREATEST` of the names so the tie-break is
-- alphabetical regardless of which side a name landed on. O(n²) pairs — fine for
-- an interview; mention a `LAG` over `ORDER BY score` for the O(n log n) version
-- (the closest pair is always adjacent in sorted order).
-- Expected: Ann, Lisa, 5 — Jack/Sam and Ann/Mia also differ by 5; (Ann, Lisa) sorts first.
-- @solution
SELECT LEAST(a.student, b.student)    AS one_student,
       GREATEST(a.student, b.student) AS other_student,
       ABS(a.score - b.score)         AS score_diff
FROM sat_scores a
JOIN sat_scores b ON a.id < b.id
ORDER BY score_diff, one_student, other_student
LIMIT 1;
-- @alt
-- O(n log n): compare each student with the next one by score.
SELECT LEAST(student, next_student) AS one_student,
       GREATEST(student, next_student) AS other_student,
       next_score - score AS score_diff
FROM (
  SELECT student, score,
         LEAD(student) OVER (ORDER BY score, student) AS next_student,
         LEAD(score)   OVER (ORDER BY score, student) AS next_score
  FROM sat_scores
) t
WHERE next_student IS NOT NULL
ORDER BY score_diff, one_student, other_student
LIMIT 1;
