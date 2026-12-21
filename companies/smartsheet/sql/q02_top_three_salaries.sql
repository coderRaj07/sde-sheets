-- # Q2. Find the top three salaries in each department
-- topic: SQL · window functions, ranking
-- source: Interview Query question bank (listed in the Smartsheet question collection)
-- check: ordered
-- ref: Window functions | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_1.html#-%F0%9D%97%AA%F0%9D%97%B6%F0%9D%97%BB%F0%9D%97%B1%F0%9D%97%BC%F0%9D%98%84-%F0%9D%97%99%F0%9D%98%82%F0%9D%97%BB%F0%9D%97%B0%F0%9D%98%81%F0%9D%97%B6%F0%9D%97%BC%F0%9D%97%BB%F0%9D%98%80
-- ref: Top 3 orders per customer (window function) | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_4.html#-13-top-3-orders-per-customer-by-value-using-window-function
-- ref: Nth highest salary | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_2.html#15-how-do-you-find-the-nth-highest-salary-from-the-employee-table
--
-- ## Question
-- "Given the employees and departments tables, get the top 3 highest employee salaries by
-- department." Tables `employees` and `departments(id, name)`.
-- For every department, return the employees with the top three salaries:
-- `employee_name` (first + last name), `department_name`, `salary`.
-- If a department has fewer than three employees, return all of them.
-- Order by department name ascending, then salary descending, then name.
--
-- ## Approach
-- Rank inside each department with `PARTITION BY department_id`. Pick the ranking
-- function deliberately and say it out loud:
-- * `ROW_NUMBER` — exactly 3 people, ties broken arbitrarily.
-- * `RANK` — ties share a rank, gaps after ties (1,1,3).
-- * `DENSE_RANK` — top 3 **salary values**, ties share a rank, no gaps (1,1,2).
-- "Top three salaries" usually means distinct salary values → DENSE_RANK.
-- Expected: Engineering and Sales return 4 people each because of salary ties.
-- @solution
SELECT employee_name, department_name, salary
FROM (
  SELECT e.first_name || ' ' || e.last_name AS employee_name,
         d.name AS department_name,
         e.salary,
         DENSE_RANK() OVER (PARTITION BY e.department_id ORDER BY e.salary DESC) AS rnk
  FROM employees e
  JOIN departments d ON d.id = e.department_id
) ranked
WHERE rnk <= 3
ORDER BY department_name, salary DESC, employee_name;
