-- # Q13. Find empty neighborhoods
-- topic: SQL · anti-join, filtering
-- source: Smartsheet Software Engineer question collection (Interview Query)
-- check: unordered
-- ref: Customers who never order (LeetCode 183) | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_3.html#-4-customers-who-never-order-httpslnkdindpzpakff
-- ref: Products never purchased | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_4.html#-9-find-products-that-were-never-purchased-by-any-customer
-- ref: Users who never made a transaction | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_2.html#14-write-a-query-to-find-users-who-have-never-made-a-transaction
--
-- ## Question
-- Tables `neighborhoods(id, name, city_id)` and `users(id, name, neighborhood_id)`.
-- Return the names of neighborhoods that have **no** users.
--
-- ## Approach
-- Anti-join: `LEFT JOIN ... WHERE u.id IS NULL`, or `NOT EXISTS`.
-- Trap: `WHERE id NOT IN (SELECT neighborhood_id FROM users)` returns **nothing**
-- here, because one user has a NULL neighborhood_id and `x NOT IN (..., NULL)` is
-- never true. Prefer NOT EXISTS. Expected: Whitefield.
-- @solution
SELECT n.name
FROM neighborhoods n
LEFT JOIN users u ON u.neighborhood_id = n.id
WHERE u.id IS NULL;
-- @alt
SELECT n.name FROM neighborhoods n
WHERE NOT EXISTS (SELECT 1 FROM users u WHERE u.neighborhood_id = n.id);
