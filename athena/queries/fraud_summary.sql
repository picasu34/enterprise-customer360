-- ===================================================================================
-- Amazon Athena SQL Queries: Real-Time Fraud & Anomaly Summary
-- Analyzes real-time streaming alerts alongside Gold Customer demographic profiles.
-- Database: customer360_db
-- ===================================================================================

-- 1. High Velocity Fraud Summary by Channel and City
SELECT 
    f.city,
    f.channel,
    COUNT(f.txn_id) AS total_fraud_alerts,
    ROUND(SUM(CAST(f.amount AS DOUBLE)), 2) AS total_flagged_amount_usd,
    ROUND(AVG(CAST(f.amount AS DOUBLE)), 2) AS avg_flagged_amount_usd,
    ARRAY_AGG(DISTINCT f.fraud_reasons) AS primary_fraud_reasons
FROM customer360_db.realtime_fraud_alerts f
GROUP BY f.city, f.channel
ORDER BY total_fraud_alerts DESC;

-- 2. Customer Impact: Fraud Alerts Correlated with Account Risk Profile
SELECT 
    c.customer_id,
    c.full_name,
    c.segment,
    c.credit_risk_tier,
    COUNT(f.alert_id) AS fraud_attempts_count,
    ROUND(SUM(CAST(f.amount AS DOUBLE)), 2) AS attempted_fraud_amount_usd,
    MAX(f.flagged_at) AS last_flagged_timestamp
FROM customer360_db.realtime_fraud_alerts f
JOIN customer360_db.fact_customer_360 c
  ON f.customer_id = c.customer_id
GROUP BY c.customer_id, c.full_name, c.segment, c.credit_risk_tier
HAVING COUNT(f.alert_id) >= 1
ORDER BY attempted_fraud_amount_usd DESC;
