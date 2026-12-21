-- # Q1. 2nd highest salary in the engineering department
-- topic: SQL · subquery, DENSE_RANK
-- source: Smartsheet Software Engineer guide on Interview Query ("2nd Highest Salary")
-- check: unordered
-- ref: 2nd highest salary without LIMIT/OFFSET | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_4.html#-1-find-the-second-highest-salary-without-using-limit-offset-or-top
-- ref: Identify the second-highest value | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_2.html#7-how-would-you-identify-the-second-highest-value-in-a-column
-- ref: Nth highest salary | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_2.html#15-how-do-you-find-the-nth-highest-salary-from-the-employee-table
--
-- ## Question
-- "Write a SQL query to select the 2nd highest salary in the engineering department."
-- If more than one person shares the highest salary, the answer is the next highest salary.
-- Tables `employees(id, first_name, last_name, salary, department_id, ...)` and
-- `departments(id, name)`. Return one column, `salary`.
--
-- ## Approach
-- Filter to Engineering with a join, then rank **distinct** salaries. The shortest correct answer:
-- `MAX(salary)` among salaries below the department's `MAX(salary)`. It also returns NULL when
-- there is no second salary. DENSE_RANK generalises to the Nth highest. Say why
-- `ORDER BY salary DESC LIMIT 1 OFFSET 1` is wrong: with two people on 150k it returns 150k again.
-- Expected on the seed data: Engineering salaries 150k, 120k, 120k, 110k, 95k → **120000**.
-- @solution
SELECT MAX(e.salary) AS salary
FROM employees e
JOIN departments d ON d.id = e.department_id
WHERE d.name = 'Engineering'
  AND e.salary < (SELECT MAX(e2.salary)
                  FROM employees e2 JOIN departments d2 ON d2.id = e2.department_id
                  WHERE d2.name = 'Engineering');
-- @alt
-- Nth highest with DENSE_RANK (N = 2). The outer MAX turns "no row" into NULL.
SELECT MAX(salary) AS salary
FROM (
  SELECT e.salary, DENSE_RANK() OVER (ORDER BY e.salary DESC) AS rnk
  FROM employees e JOIN departments d ON d.id = e.department_id
  WHERE d.name = 'Engineering'
) ranked
WHERE rnk = 2;
