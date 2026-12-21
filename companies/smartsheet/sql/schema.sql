-- Shared schema + seed data for every Smartsheet SQL question (PostgreSQL 14+).
-- Load it once:  psql -d interview -f schema.sql
-- The sde-sheets web page loads this same file into PGlite (Postgres in the browser).

DROP TABLE IF EXISTS departments, employees, contacts, bank_transactions, products,
  transactions, events, subscriptions, comments, neighborhoods, users, t_a, t_b,
  passages, sat_scores CASCADE;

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

CREATE TABLE events (user_id INT, created_at TIMESTAMP);
INSERT INTO events VALUES
 (1,'2020-06-01 10:00'),(1,'2020-06-02 09:00'),(1,'2020-06-02 21:00'),(1,'2020-06-03 08:00'),(1,'2020-06-05 08:00'),
 (2,'2020-06-01 10:00'),(2,'2020-06-02 10:00'),(2,'2020-06-03 10:00'),(2,'2020-06-04 10:00'),(2,'2020-06-05 10:00'),
 (3,'2020-06-10 10:00'),(3,'2020-06-11 10:00'),
 (4,'2020-06-01 10:00'),(4,'2020-06-03 10:00'),
 (6,'2020-06-20 10:00'),(6,'2020-06-21 10:00'),(6,'2020-06-22 10:00'),(6,'2020-06-23 10:00');

CREATE TABLE subscriptions (user_id INT PRIMARY KEY, start_date DATE, end_date DATE);
INSERT INTO subscriptions VALUES
 (1,'2020-01-01','2020-01-31'),(2,'2020-01-16','2020-01-26'),
 (3,'2020-01-28','2020-02-06'),(4,'2020-02-16','2020-02-26');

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

CREATE TABLE passages (id INT PRIMARY KEY, body TEXT);
INSERT INTO passages VALUES (1,'Have free hours and love children'),(2,'To be or not');

CREATE TABLE sat_scores (id INT PRIMARY KEY, student TEXT, score INT);
INSERT INTO sat_scores VALUES (1,'Jack',1100),(2,'Lisa',1200),(3,'Mia',1210),(4,'Sam',1105),(5,'Ann',1205);
