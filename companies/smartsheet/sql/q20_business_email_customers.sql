-- # Q20. Customers with a business email domain
-- topic: SQL · LIKE, string matching
-- source: DataLemur "Smartsheet SQL interview questions" — company-themed practice, not a candidate report
-- check: unordered
-- ref: Subqueries | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_1.html#-subqueries
--
-- ## Question
-- From `Customers(customer_id, name, email)` (seed name `customer_emails`), return `customer_id`,
-- `name`, `email` for customers whose email address is on the `@business.com` domain.
--
-- ## Approach
-- `LIKE '%@business.com'` anchors the match at the end, so `x@notbusiness.com.evil` doesn't match.
-- Case: emails are case-insensitive, so use `ILIKE` (Postgres) or `LOWER(email)`. Performance:
-- a leading `%` can't use a normal B-tree index; for big tables store the domain in its own
-- column or use an expression index on `lower(split_part(email, '@', 2))`.
-- Expected: 102 and 104.
-- @solution
SELECT customer_id, name, email
FROM customer_emails
WHERE email ILIKE '%@business.com';
