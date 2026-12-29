-- CODE:33  Step 3.10 - our own question: how did each crop's average price change from month to month in 2025?
-- The 600 rows are a sample, so small months are not reliable. sim_quantity is simulated.
WITH monthly AS (
  SELECT c.crop, DATE_TRUNC(DATE(t.date), MONTH) AS month, COUNT(*) AS prices, ROUND(AVG(t.price), 0) AS avg_price
  FROM sales_dw.transactions AS t JOIN sales_dw.crops AS c USING (crop_id)
  GROUP BY c.crop, month)
SELECT crop, month, prices, avg_price,
       LAG(avg_price) OVER (PARTITION BY crop ORDER BY month) AS last_month,
       ROUND(100 * SAFE_DIVIDE(avg_price - LAG(avg_price) OVER (PARTITION BY crop ORDER BY month),
                               LAG(avg_price) OVER (PARTITION BY crop ORDER BY month)), 1) AS change_pct
FROM monthly ORDER BY crop, month;
