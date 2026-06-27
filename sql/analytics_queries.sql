-- ════════════════════════════════════════════════════════
-- FinTrack Analytics Queries
-- ════════════════════════════════════════════════════════

-- 1. Monthly Transaction Volume & Value Trend

SELECT 
      year,
      month,
      month_name,
      quarter,
      COUNT(*)  AS total_transactions,
      ROUND(SUM(amount),2) AS total_value,
      ROUND(AVG(amount),2) AS avg_transaction_value
FROM transactions
GROUP BY year, month, month_name, quarter
ORDER BY year, month;


--2. Revenue by Category (where the money flows)
SELECT 
      Category,
      COUNT(*)   AS txn_count,
      ROUND(SUM(AMOUNT),2) AS total_amount,
      ROUND(AVG(amount),2) AS avg_amount,
      ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER(), 2) AS pct_of_all_txns
FROM transactions
GROUP BY Category
ORDER BY total_amount DESC;

--3. Channel performance (mobile vs web vs branch vs atm vs pos)
SELECT
    channel,
    COUNT(*)              AS txn_count,
    ROUND(SUM(amount),2)   AS total_value,
    ROUND(AVG(amount),2)   AS avg_value,
    ROUND(100.0 * SUM(CASE WHEN status='failed' THEN 1 ELSE 0 END) / COUNT(*), 2) AS failure_rate_pct
FROM transactions
GROUP BY channel
ORDER BY total_value DESC;

-- 4. Customer Segmentation by Account Type
SELECT
    account_type,
    COUNT(DISTINCT customer_id) AS num_customers,
    COUNT(*)                    AS total_txns,
    ROUND(SUM(amount),2)        AS total_value,
    ROUND(AVG(amount),2)        AS avg_txn_value
FROM transactions
GROUP BY account_type
ORDER BY total_value DESC;


-- 5. Top 20 Highest-Value Customers (VIP detection)
SELECT
    customer_id,
    COUNT(*)             AS txn_count,
    ROUND(SUM(amount),2)  AS total_spent,
    ROUND(AVG(amount),2)  AS avg_txn_value
FROM transactions
GROUP BY customer_id
ORDER BY total_spent DESC
LIMIT 20;


-- 6. Transaction Status Breakdown (Risk/Ops view)
SELECT
    status,
    COUNT(*) AS txn_count,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_of_total
FROM transactions
GROUP BY status
ORDER BY txn_count DESC;


-- 7. Day-of-Week Transaction Pattern
SELECT
    day_of_week,
    COUNT(*)            AS txn_count,
    ROUND(AVG(amount),2) AS avg_amount
FROM transactions
GROUP BY day_of_week
ORDER BY txn_count DESC;


-- 8. Amount Bucket Distribution (risk profiling)
SELECT
    amount_bucket,
    COUNT(*)              AS txn_count,
    ROUND(SUM(amount),2)   AS total_value,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_of_txns
FROM transactions
GROUP BY amount_bucket
ORDER BY total_value DESC;


-- 9. State-wise Transaction Concentration (geo view)
SELECT
    state,
    COUNT(DISTINCT customer_id) AS num_customers,
    COUNT(*)                    AS txn_count,
    ROUND(SUM(amount),2)        AS total_value
FROM transactions
GROUP BY state
ORDER BY total_value DESC
LIMIT 10;


-- 10. Credit vs Debit Flow Summary
SELECT
    transaction_type,
    COUNT(*)              AS txn_count,
    ROUND(SUM(amount),2)   AS total_value,
    ROUND(AVG(amount),2)   AS avg_value
FROM transactions
GROUP BY transaction_type;


