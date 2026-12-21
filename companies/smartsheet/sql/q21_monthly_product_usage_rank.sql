-- # Q21. Monthly product usage per customer, ranked
-- topic: SQL · GROUP BY + RANK over groups
-- source: DataLemur "Smartsheet SQL interview questions" — company-themed practice, not a candidate report
-- check: ordered
-- ref: Yearly sales rank that resets each year | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_4.html#-20-yearly-product-sales-rank-reset-each-year
-- ref: Window functions | https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_1.html#-%F0%9D%97%AA%F0%9D%97%B6%F0%9D%97%BB%F0%9D%97%B1%F0%9D%97%BC%F0%9D%98%84-%F0%9D%97%99%F0%9D%98%82%F0%9D%97%BB%F0%9D%97%B0%F0%9D%98%81%F0%9D%97%B6%F0%9D%97%BC%F0%9D%97%BB%F0%9D%98%80
--
-- ## Question
-- `customers(customer_id, signup_date, plan_type)` (seed name `plan_customers`) and
-- `product_usage(usage_id, customer_id, product_id, usage_date)`. For customers who signed up
-- before 2022, count usage per month, customer and product, and rank customers within each
-- (month, product) by usage count. Return `month`, `customer_id`, `product_id`, `usage_count`,
-- `usage_rank`, ordered by month, product_id, usage_rank, customer_id.
--
-- ## Approach
-- Group first, then rank: a window function runs after GROUP BY, so `COUNT(*)` can be the window's
-- ORDER BY. Partition the RANK by `(month, product_id)`. Customer 105 signed up in 2022 and must
-- be excluded.
-- @solution
SELECT DATE_TRUNC('month', u.usage_date)::date AS month,
       u.customer_id,
       u.product_id,
       COUNT(*) AS usage_count,
       RANK() OVER (PARTITION BY DATE_TRUNC('month', u.usage_date), u.product_id
                    ORDER BY COUNT(*) DESC) AS usage_rank
FROM product_usage u
JOIN plan_customers c ON c.customer_id = u.customer_id
WHERE c.signup_date < '2022-01-01'
GROUP BY DATE_TRUNC('month', u.usage_date), u.customer_id, u.product_id
ORDER BY month, product_id, usage_rank, customer_id;
