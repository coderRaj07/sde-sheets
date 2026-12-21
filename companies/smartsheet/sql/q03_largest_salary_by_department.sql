-- # Q3. Find the largest salary by department
-- topic: SQL · GROUP BY, window functions
-- source: Interview Query question bank (listed in the Smartsheet question collection)
-- check: ordered
-- ref: Aggregate functions | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_1.html#-aggregate-functions
-- ref: Department with the highest total salary | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_4.html#-12-department-with-the-highest-total-salary
-- ref: Employees with same salary in same department | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_4.html#-11-employees-with-same-salary-in-same-department
--
-- ## Question
-- "Given a table called employees, get the largest salary of any employee by department."
-- (Interview Query's table has a `department` text column; here the name comes from `departments`.)
-- Return each department's name and its largest salary (`department_name`,
-- `largest_salary`), ordered by department name. Departments with no employees
-- should appear with NULL. Follow-up: also return who earns it (ties included).
--
-- ## Approach
-- `LEFT JOIN` from departments so empty departments (HR) survive, then `MAX`.
-- Follow-up: rank inside each department and keep rank 1 — `RANK` keeps ties.
-- A common bug: `SELECT name, MAX(salary) ... GROUP BY department_id` — `name`
-- is not grouped, so Postgres rejects it (MySQL without ONLY_FULL_GROUP_BY
-- returns an arbitrary name).
-- @solution
SELECT d.name AS department_name, MAX(e.salary) AS largest_salary
FROM departments d
LEFT JOIN employees e ON e.department_id = d.id
GROUP BY d.id, d.name
ORDER BY d.name;
-- @alt
-- Follow-up: who earns the largest salary in each department (ties kept).
SELECT department_name, employee_name, salary
FROM (
  SELECT d.name AS department_name, e.first_name AS employee_name, e.salary,
         RANK() OVER (PARTITION BY d.id ORDER BY e.salary DESC) AS rnk
  FROM departments d JOIN employees e ON e.department_id = d.id
) t
WHERE rnk = 1
ORDER BY department_name;
