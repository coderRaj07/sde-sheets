-- # Q1. Find the second-highest salary
-- topic: SQL · subquery, DENSE_RANK
-- source: Smartsheet Software Engineer question collection (Interview Query)
-- check: unordered
-- ref: 2nd highest salary without LIMIT/OFFSET | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_4.html#-1-find-the-second-highest-salary-without-using-limit-offset-or-top
-- ref: Identify the second-highest value | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_2.html#7-how-would-you-identify-the-second-highest-value-in-a-column
-- ref: Nth highest salary | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_2.html#15-how-do-you-find-the-nth-highest-salary-from-the-employee-table
--
-- ## Question
-- Table `employees(id, first_name, last_name, salary, department_id, ...)`.
-- Return the second-highest **distinct** salary as `second_highest_salary`.
-- Return NULL if there is no second-highest salary.
--
-- ## Approach
-- Two salaries can tie for first (or second), so rank **distinct** values.
-- `MAX(salary) WHERE salary < MAX(salary)` is the shortest answer and returns NULL
-- automatically. DENSE_RANK generalises to the Nth highest. Say why not
-- `ORDER BY salary DESC LIMIT 1 OFFSET 1`: it breaks on ties (returns 120000 twice
-- only if you forget DISTINCT) and returns no row instead of NULL.
-- Expected on the seed data: **120000**.
-- @solution
SELECT MAX(salary) AS second_highest_salary
FROM employees
WHERE salary < (SELECT MAX(salary) FROM employees);
-- @alt
-- Nth highest with DENSE_RANK (N = 2); the outer aggregate turns "no row" into NULL.
SELECT MAX(salary) AS second_highest_salary
FROM (
  SELECT salary, DENSE_RANK() OVER (ORDER BY salary DESC) AS rnk
  FROM employees
) ranked
WHERE rnk = 2;
