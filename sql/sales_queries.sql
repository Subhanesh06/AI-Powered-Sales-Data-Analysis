-- AI-Powered Sales Data Analysis
-- Database: sales_analysis

-- 1. Overall Sales Performance
SELECT
    ROUND(SUM(net_revenue)::NUMERIC, 2) AS total_revenue,
    ROUND(SUM(profit)::NUMERIC, 2) AS total_profit,
    ROUND(
        (SUM(profit) / NULLIF(SUM(net_revenue), 0) * 100)::NUMERIC, 2
    ) AS profit_margin,
    COUNT(DISTINCT order_id) AS total_orders,
    ROUND(
        (SUM(net_revenue) / NULLIF(COUNT(DISTINCT order_id), 0))::NUMERIC, 2
    ) AS average_order_value
FROM order_items;


-- 2. Category Performance
SELECT
    p.category,
    ROUND(SUM(oi.net_revenue)::NUMERIC, 2) AS total_revenue,
    ROUND(SUM(oi.profit)::NUMERIC, 2) AS total_profit,
    ROUND(
        (SUM(oi.profit) / NULLIF(SUM(oi.net_revenue), 0) * 100)::NUMERIC, 2
    ) AS profit_margin
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
GROUP BY p.category
ORDER BY total_revenue DESC;


-- 3. Regional Sales Performance
SELECT
    c.region,
    ROUND(SUM(oi.net_revenue)::NUMERIC, 2) AS total_revenue,
    ROUND(SUM(oi.profit)::NUMERIC, 2) AS total_profit
FROM order_items oi
JOIN orders o ON oi.order_id = o.order_id
JOIN customers c ON o.customer_id = c.customer_id
GROUP BY c.region
ORDER BY total_revenue DESC;


-- 4. Monthly Sales Trend
SELECT
    DATE_TRUNC('month', o.order_date)::DATE AS sales_month,
    ROUND(SUM(oi.net_revenue)::NUMERIC, 2) AS monthly_revenue,
    ROUND(SUM(oi.profit)::NUMERIC, 2) AS monthly_profit,
    COUNT(DISTINCT o.order_id) AS total_orders
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
GROUP BY sales_month
ORDER BY sales_month;


-- 5. Customer Segment Analysis
SELECT
    c.customer_segment,
    ROUND(SUM(oi.net_revenue)::NUMERIC, 2) AS total_revenue,
    ROUND(SUM(oi.profit)::NUMERIC, 2) AS total_profit,
    ROUND(
        (SUM(oi.profit) / NULLIF(SUM(oi.net_revenue), 0) * 100)::NUMERIC, 2
    ) AS profit_margin
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
JOIN order_items oi ON o.order_id = oi.order_id
GROUP BY c.customer_segment
ORDER BY total_revenue DESC;


-- 6. Discount Impact on Profitability
SELECT
    discount_pct,
    ROUND(SUM(net_revenue)::NUMERIC, 2) AS total_revenue,
    ROUND(SUM(profit)::NUMERIC, 2) AS total_profit,
    ROUND(
        (SUM(profit) / NULLIF(SUM(net_revenue), 0) * 100)::NUMERIC, 2
    ) AS profit_margin
FROM order_items
GROUP BY discount_pct
ORDER BY discount_pct;


-- 7. Top 10 Products by Profit
SELECT
    p.product_id,
    p.product_name,
    p.category,
    ROUND(SUM(oi.net_revenue)::NUMERIC, 2) AS total_revenue,
    ROUND(SUM(oi.profit)::NUMERIC, 2) AS total_profit
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
GROUP BY p.product_id, p.product_name, p.category
ORDER BY total_profit DESC
LIMIT 10;


-- 8. Order Status Analysis
SELECT
    order_status,
    COUNT(*) AS total_orders,
    ROUND(
        (COUNT(*) * 100.0 / SUM(COUNT(*)) OVER ())::NUMERIC, 2
    ) AS order_percentage
FROM orders
GROUP BY order_status
ORDER BY total_orders DESC;