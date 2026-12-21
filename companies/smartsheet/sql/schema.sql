-- Shared schema + seed data for every Smartsheet SQL question (PostgreSQL 14+).
-- Load it once:  psql -d interview -f schema.sql
-- The sde-sheets web page loads this same file into PGlite (Postgres in the browser).

DROP TABLE IF EXISTS departments, employees, contacts, user_rows, bank_transactions, products,
  transactions, events, subscriptions, comments, neighborhoods, users, t_a, t_b, ads,
  download_facts, passages, sat_scores, sheet_users, projects, daily_activity,
  plan_subscriptions, customer_emails, plan_customers, product_usage, login_activity CASCADE;

CREATE TABLE departments (id INT PRIMARY KEY, name TEXT NOT NULL);
INSERT INTO departments VALUES (1,'Engineering'),(2,'Sales'),(3,'Marketing'),(4,'HR');

CREATE TABLE employees (
  id INT PRIMARY KEY, first_name TEXT, last_name TEXT, salary INT,
  department_id INT REFERENCES departments(id), manager_id INT, joined_at DATE);
INSERT INTO employees VALUES
 (1,'Asha','Rao',150000,1,NULL,'2019-03-01'),
 (2,'Ben','Cole',120000,1,1,'2020-06-15'),
 (3,'Chen','Li',120000,1,1,'2021-01-10'),
 (4,'Dev','Shah',110000,1,1,'2022-08-01'),
 (5,'Eva','Lund',95000,1,2,'2023-02-20'),
 (6,'Farah','Khan',90000,2,NULL,'2018-11-05'),
 (7,'Gus','Park',85000,2,6,'2020-04-01'),
 (8,'Hana','Mori',85000,2,6,'2021-09-12'),
 (9,'Ivan','Petrov',70000,2,6,'2024-01-08'),
 (10,'Jay','Wong',60000,3,NULL,'2022-05-30'),
 (11,'Kim','Ortiz',65000,3,10,'2023-07-17');

CREATE TABLE contacts (id INT PRIMARY KEY, name TEXT, email TEXT);
INSERT INTO contacts VALUES
 (1,'Asha','asha@x.com'),(2,'Ben','ben@x.com'),(3,'Asha','asha@x.com'),
 (4,'Chen','chen@x.com'),(5,'Ben','ben@x.com'),(6,'Asha','asha@x.com'),(7,'Dev','dev@x.com');

-- Interview Query calls this table "users"; renamed here because "users" is used below.
-- No primary key, so whole rows can repeat.
CREATE TABLE user_rows (id INT, name TEXT, created_at DATE);
INSERT INTO user_rows VALUES
 (1,'Asha','2020-01-01'),(2,'Ben','2020-01-02'),(1,'Asha','2020-01-01'),
 (3,'Chen','2020-01-03'),(2,'Ben','2020-01-02'),(1,'Asha','2020-01-01'),(4,'Dev','2020-01-04');

CREATE TABLE bank_transactions (id INT PRIMARY KEY, created_at TIMESTAMP, transaction_value NUMERIC(10,2));
INSERT INTO bank_transactions VALUES
 (1,'2020-01-01 09:15:00',100.00),(2,'2020-01-01 18:40:00',250.50),
 (3,'2020-01-01 12:00:00',75.25),(4,'2020-01-02 08:00:00',20.00),
 (5,'2020-01-02 23:59:00',900.00),(6,'2020-01-03 10:30:00',42.00);

CREATE TABLE neighborhoods (id INT PRIMARY KEY, name TEXT, city_id INT);
INSERT INTO neighborhoods VALUES (1,'Indiranagar',1),(2,'Koramangala',1),(3,'Whitefield',1),(4,'Bandra',2);

CREATE TABLE users (id INT PRIMARY KEY, name TEXT, neighborhood_id INT REFERENCES neighborhoods(id), created_at DATE);
INSERT INTO users VALUES
 (1,'Amit',1,'2019-01-05'),(2,'Bela',1,'2019-02-11'),(3,'Chirag',2,'2019-03-20'),
 (4,'Divya',4,'2019-06-01'),(5,'Esha',NULL,'2020-01-15'),(6,'Faiz',2,'2020-02-02');

CREATE TABLE products (id INT PRIMARY KEY, name TEXT, price NUMERIC(10,2));
INSERT INTO products VALUES (1,'Pro plan',30.00),(2,'Team plan',100.00),(3,'Add-on',5.00);

CREATE TABLE transactions (
  id INT PRIMARY KEY, user_id INT REFERENCES users(id), product_id INT REFERENCES products(id),
  quantity INT, created_at TIMESTAMP);
INSERT INTO transactions VALUES
 -- user 1: 4 orders in 2019 and 4 in 2020 (qualifies for "customer orders")
 (1,1,1,1,'2019-01-10 10:00'),(2,1,3,2,'2019-03-10 10:00'),(3,1,1,1,'2019-05-10 10:00'),(4,1,3,1,'2019-07-10 10:00'),
 (5,1,2,1,'2020-01-05 09:00'),(6,1,3,3,'2020-01-05 15:00'),(7,1,1,1,'2020-02-11 10:00'),(8,1,3,1,'2020-03-01 10:00'),
 -- user 2: 4 orders in 2019, only 2 in 2020
 (9,2,1,1,'2019-02-01 10:00'),(10,2,1,1,'2019-04-01 10:00'),(11,2,1,1,'2019-06-01 10:00'),(12,2,1,1,'2019-08-01 10:00'),
 (13,2,2,2,'2020-01-20 11:00'),(14,2,3,1,'2020-01-20 18:00'),
 -- user 3: single purchase day (no upsell)
 (15,3,2,1,'2020-02-14 12:00'),(16,3,3,4,'2020-02-14 12:30'),
 -- user 4: buys again on a later day (upsell)
 (17,4,1,1,'2020-03-03 08:00'),(18,4,2,1,'2020-03-09 08:00'),
 -- user 6
 (19,6,2,3,'2020-02-28 20:00');

CREATE TABLE events (user_id INT, created_at TIMESTAMP, url TEXT);
INSERT INTO events (user_id, created_at) VALUES
 (1,'2020-06-01 10:00'),(1,'2020-06-02 09:00'),(1,'2020-06-02 21:00'),(1,'2020-06-03 08:00'),(1,'2020-06-05 08:00'),
 (2,'2020-06-01 10:00'),(2,'2020-06-02 10:00'),(2,'2020-06-03 10:00'),(2,'2020-06-04 10:00'),(2,'2020-06-05 10:00'),
 (3,'2020-06-10 10:00'),(3,'2020-06-11 10:00'),
 (4,'2020-06-01 10:00'),(4,'2020-06-03 10:00'),
 (5,'2020-06-30 23:00'),
 (6,'2020-06-20 10:00'),(6,'2020-06-21 10:00'),(6,'2020-06-22 10:00'),(6,'2020-06-23 10:00');
UPDATE events SET url = '/sheets/' || user_id;

CREATE TABLE subscriptions (user_id INT PRIMARY KEY, start_date DATE, end_date DATE);  -- end_date NULL = ongoing
INSERT INTO subscriptions VALUES
 (1,'2020-01-01','2020-01-31'),(2,'2020-01-16','2020-01-26'),
 (3,'2020-01-28','2020-02-06'),(4,'2020-02-16','2020-02-26'),
 (5,'2020-02-20',NULL);  -- still active: not a completed subscription

CREATE TABLE comments (id INT PRIMARY KEY, user_id INT REFERENCES users(id), body TEXT, created_at TIMESTAMP);
INSERT INTO comments VALUES
 (1,1,'nice','2020-01-03'),(2,1,'+1','2020-01-09'),(3,1,'ok','2020-01-20'),
 (4,2,'hi','2020-01-04'),(5,2,'lgtm','2020-01-30'),
 (6,3,'yo','2020-01-12'),
 (7,4,'late','2020-02-01'),
 (8,6,'hey','2020-01-15');

CREATE TABLE t_a (k INT);
CREATE TABLE t_b (k INT);
INSERT INTO t_a VALUES (1),(1),(2),(3),(NULL);
INSERT INTO t_b VALUES (1),(1),(1),(2),(4),(NULL);

-- N online ads; a lower id means a more popular ad.
CREATE TABLE ads (id INT PRIMARY KEY, name TEXT, cost NUMERIC(10,2));
INSERT INTO ads SELECT g, 'ad_' || g, 10 * g FROM generate_series(1, 10) g;

CREATE TABLE download_facts (user_id INT, date DATE, downloads INT);
INSERT INTO download_facts VALUES
 (1,'2020-08-24',10),(2,'2020-08-24',30),(3,'2020-08-24',30),(4,'2020-08-24',5),(5,'2020-08-24',20),
 (1,'2020-08-25',50),(2,'2020-08-25',40),(3,'2020-08-25',30),(4,'2020-08-25',20);

CREATE TABLE passages (id INT PRIMARY KEY, body TEXT);
INSERT INTO passages VALUES
 (1,'Have free hours and love children? Drive kids to school, soccer practice and other activities'),
 (2,'To be or not');

CREATE TABLE sat_scores (id INT PRIMARY KEY, student TEXT, score INT);
INSERT INTO sat_scores VALUES (1,'Jack',1100),(2,'Lisa',1200),(3,'Mia',1210),(4,'Sam',1105),(5,'Ann',1205);

-- ---------------------------------------------------------------------------------------------
-- DataLemur's Smartsheet-themed practice set (SQL Q17-Q22). Table names are prefixed where they
-- would clash with the tables above; the original names are noted.

CREATE TABLE sheet_users (user_id INT PRIMARY KEY, user_name TEXT);           -- DataLemur: users
INSERT INTO sheet_users VALUES (6654,'John Doe'),(8212,'Jane Smith'),(5116,'Jim Brown'),(9082,'Sarah Connor');
CREATE TABLE projects (project_id INT PRIMARY KEY, user_id INT, creation_date DATE);
INSERT INTO projects SELECT 3600 + g, 6654, DATE '2022-05-01' + g FROM generate_series(1, 11) g;  -- 11 in May
INSERT INTO projects VALUES (4202,8212,'2022-05-02'),(5425,8212,'2022-05-05'),(3657,8212,'2022-05-08'),
 (7001,5116,'2022-04-30'),(7002,5116,'2022-06-01');

CREATE TABLE daily_activity (activity_date DATE, user_id INT);               -- DataLemur: user_activity
INSERT INTO daily_activity VALUES
 ('2022-06-01',1),('2022-06-01',2),('2022-06-02',2),('2022-06-03',3),('2022-06-04',1),('2022-06-04',2),
 ('2022-06-05',2),('2022-06-05',3),('2022-06-06',1),('2022-06-07',2),('2022-06-07',3);

CREATE TABLE plan_subscriptions (subscription_id INT, user_id INT, upgrade_date DATE, subscription_type TEXT); -- DataLemur: subscriptions
INSERT INTO plan_subscriptions VALUES
 (100,123,'2019-06-08','Premium'),(200,265,'2019-06-10','Standard'),(300,123,'2019-06-15','Premium'),
 (400,192,'2019-06-17','Standard'),(500,981,'2019-07-05','Premium'),(600,192,'2019-07-06','Standard'),
 (700,123,'2019-07-07','Premium'),(800,362,'2020-08-18','Premium'),(900,265,'2020-06-02','Standard');

CREATE TABLE customer_emails (customer_id INT PRIMARY KEY, name TEXT, email TEXT);  -- DataLemur: Customers
INSERT INTO customer_emails VALUES
 (101,'John Smith','smith@gmail.com'),(102,'Peter Johnson','peterj@business.com'),
 (103,'Kim Williams','kimwi@gmail.com'),(104,'Sara Davis','sara.davis@business.com'),
 (105,'Robert Miller','rmiller@gmail.com'),(106,'Fake Biz','x@notbusiness.com.evil');

CREATE TABLE plan_customers (customer_id INT PRIMARY KEY, signup_date DATE, plan_type TEXT);  -- DataLemur: customers
INSERT INTO plan_customers VALUES (101,'2021-07-01','Premium'),(102,'2021-08-15','Basic'),
 (103,'2021-09-20','Pro'),(104,'2021-10-10','Pro'),(105,'2022-01-05','Basic');
CREATE TABLE product_usage (usage_id INT PRIMARY KEY, customer_id INT, product_id INT, usage_date DATE);
INSERT INTO product_usage VALUES
 (1,101,1,'2022-01-01'),(2,101,2,'2022-01-10'),(3,102,1,'2022-01-20'),(4,103,2,'2022-02-01'),
 (5,101,1,'2022-02-02'),(6,104,1,'2022-02-10'),(7,102,2,'2022-02-20'),(8,101,1,'2022-02-21'),
 (9,103,2,'2022-03-01'),(10,105,1,'2022-02-03');

CREATE TABLE login_activity (activity_id INT PRIMARY KEY, user_id INT, activity_date TIMESTAMP, action_type TEXT); -- DataLemur: user_activity
INSERT INTO login_activity VALUES
 (205,4501,'2022-08-10 11:00','login'),(507,3894,'2022-08-14 09:50','login'),(665,6002,'2022-08-17 06:30','login'),
 (702,4501,'2022-08-18 08:10','login'),(888,6002,'2022-08-18 22:00','logout'),(901,7777,'2022-08-19 09:00','login');
