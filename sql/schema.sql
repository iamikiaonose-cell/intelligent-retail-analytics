PRAGMA foreign_keys = ON;
CREATE TABLE customers(id INTEGER PRIMARY KEY, region TEXT NOT NULL);
CREATE TABLE orders(id INTEGER PRIMARY KEY, day TEXT NOT NULL,
 customer_id INTEGER NOT NULL REFERENCES customers(id), channel TEXT NOT NULL,
 category TEXT NOT NULL, units INTEGER NOT NULL CHECK(units > 0),
 price_cents INTEGER NOT NULL CHECK(price_cents > 0),
 cost_cents INTEGER NOT NULL CHECK(cost_cents > 0),
 discount INTEGER NOT NULL CHECK(discount BETWEEN 0 AND 95));
CREATE INDEX orders_day ON orders(day);
CREATE INDEX orders_customer ON orders(customer_id);
CREATE VIEW sales AS SELECT *, units * price_cents * (100-discount) / 100 AS revenue_cents,
 units * cost_cents AS total_cost_cents FROM orders;
CREATE VIEW daily AS SELECT day, channel, count(*) AS orders,
 sum(revenue_cents) AS revenue_cents, sum(total_cost_cents) AS cost_cents
 FROM sales GROUP BY day, channel;
