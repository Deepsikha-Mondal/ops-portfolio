-- Olist marketplace case study (SQLite)
-- Late = delivered to the customer after the estimated delivery date (compared by day).
-- Run everything with:  python run_queries.py <folder with the Olist CSVs>

-- name: 01_overall_delivery
-- question: How often do delivered orders arrive late?
SELECT COUNT(*) AS delivered_orders,
       SUM(late) AS late_orders,
       ROUND(100.0 * AVG(late), 1) AS late_pct,
       ROUND(AVG(delivery_days), 1) AS avg_delivery_days
FROM delivered;

-- name: 02_late_by_month
-- question: Which months had delivery problems?
SELECT strftime('%Y-%m', order_purchase_timestamp) AS month,
       COUNT(*) AS orders,
       ROUND(100.0 * AVG(late), 1) AS late_pct
FROM delivered
GROUP BY month
HAVING COUNT(*) >= 100
ORDER BY month;

-- name: 03_reviews_by_delay
-- question: What does a late delivery do to the review score?
WITH review AS (
    SELECT order_id, AVG(review_score) AS score
    FROM reviews GROUP BY order_id
)
SELECT CASE WHEN days_late <= 0 THEN '1. On time or early'
            WHEN days_late <= 3 THEN '2. 1-3 days late'
            WHEN days_late <= 7 THEN '3. 4-7 days late'
            ELSE '4. Over a week late' END AS delay,
       COUNT(*) AS orders,
       ROUND(AVG(score), 2) AS avg_score,
       ROUND(100.0 * AVG(score <= 2), 1) AS pct_1_or_2_star
FROM delivered JOIN review USING (order_id)
GROUP BY delay ORDER BY delay;

-- name: 04_worst_sellers
-- question: Among sellers with 100+ delivered orders, who is late most often?
SELECT substr(seller_id, 1, 8) AS seller,
       seller_state,
       COUNT(*) AS orders,
       SUM(late) AS late_orders,
       ROUND(100.0 * AVG(late), 1) AS late_pct
FROM seller_orders
GROUP BY seller_id
HAVING COUNT(*) >= 100
ORDER BY late_pct DESC, orders DESC
LIMIT 10;

-- name: 05_late_concentration
-- question: How many sellers account for half of all late seller-orders?
WITH per_seller AS (
    SELECT seller_id, SUM(late) AS late_orders
    FROM seller_orders GROUP BY seller_id
), ranked AS (
    SELECT late_orders,
           SUM(late_orders) OVER (ORDER BY late_orders DESC, seller_id) AS running,
           SUM(late_orders) OVER () AS total
    FROM per_seller
)
SELECT (SELECT COUNT(*) FROM per_seller) AS sellers,
       SUM(running - late_orders < 0.5 * total) AS sellers_for_half,
       MAX(total) AS late_seller_orders
FROM ranked;

-- name: 06_where_the_delay_starts
-- question: For late orders, did the seller hand over late or was it the carrier?
SELECT CASE WHEN handed_over_late = 1 THEN 'Seller handed over late'
            ELSE 'Handed over on time' END AS cause,
       COUNT(*) AS late_orders,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct
FROM seller_orders
WHERE late = 1 AND handed_over_late IS NOT NULL
GROUP BY cause ORDER BY late_orders DESC;

-- name: 07_late_by_customer_state
-- question: Which customer states get the most late deliveries (500+ orders)?
SELECT c.customer_state AS state,
       COUNT(*) AS orders,
       ROUND(100.0 * AVG(d.late), 1) AS late_pct,
       ROUND(AVG(d.delivery_days), 1) AS avg_days
FROM delivered d JOIN customers c USING (customer_id)
GROUP BY state HAVING COUNT(*) >= 500
ORDER BY late_pct DESC LIMIT 10;

-- name: 08_categories_with_low_reviews
-- question: Which categories (500+ orders) get the lowest scores?
WITH review AS (
    SELECT order_id, AVG(review_score) AS score FROM reviews GROUP BY order_id
), order_category AS (
    SELECT DISTINCT i.order_id,
           COALESCE(t.product_category_name_english, p.product_category_name) AS category
    FROM order_items i
    JOIN products p USING (product_id)
    LEFT JOIN translation t USING (product_category_name)
    WHERE p.product_category_name IS NOT NULL
)
SELECT category, COUNT(*) AS orders, ROUND(AVG(score), 2) AS avg_score
FROM order_category JOIN review USING (order_id)
GROUP BY category HAVING COUNT(*) >= 500
ORDER BY avg_score LIMIT 10;
