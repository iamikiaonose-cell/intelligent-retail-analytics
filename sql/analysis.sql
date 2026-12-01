-- Run against outputs/retail.sqlite.
SELECT channel, substr(day,1,7) AS month, sum(orders) AS order_count,
 round(sum(revenue_cents)/100.0,2) AS revenue,
 round(sum(revenue_cents-cost_cents)/100.0,2) AS gross_profit
 FROM daily GROUP BY channel, month ORDER BY month, channel;

SELECT region, count(DISTINCT customer_id) AS active_customers,
 round(sum(revenue_cents)/100.0,2) AS revenue
 FROM sales JOIN customers ON customers.id=sales.customer_id GROUP BY region;
