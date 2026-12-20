WITH unique_customers AS (
  SELECT DISTINCT customer_id, city, channel FROM customers
)
SELECT c.customer_id, c.city, c.channel, o.order_id, o.order_date, o.amount
FROM unique_customers c JOIN orders o ON o.customer_id = c.customer_id
ORDER BY c.customer_id, o.order_date, o.order_id;
