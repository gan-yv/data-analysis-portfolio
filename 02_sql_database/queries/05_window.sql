-- 业务问题：每日销售额、累计销售额、7 日移动平均（窗口函数）
WITH daily AS (
    SELECT order_date,
           ROUND(SUM(pay_amount), 2) AS daily_sales
    FROM orders
    WHERE order_status = 'paid'
    GROUP BY order_date
)
SELECT order_date,
       daily_sales,
       -- 按日期滚动求和：累计销售额
       ROUND(SUM(daily_sales) OVER (ORDER BY order_date), 2) AS cumulative_sales,
       -- 当前行及前 6 行共 7 天的移动平均
       ROUND(AVG(daily_sales) OVER (ORDER BY order_date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW), 2) AS sales_ma7
FROM daily
ORDER BY order_date;
