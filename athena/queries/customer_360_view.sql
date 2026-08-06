-- ===================================================================================
-- Amazon Athena SQL Queries: Customer 360 Unified Analytics
-- Target Engine: Serverless ANSI SQL over Gold Apache Iceberg Tables
-- Database: customer360_db
-- ===================================================================================

-- 1. Create External Table / Iceberg Table Definition for Athena
CREATE TABLE IF NOT EXISTS customer360_db.fact_customer_360 (
    customer_id STRING,
    first_name STRING,
    last_name STRING,
    full_name STRING,
    ssn_masked STRING,
    email STRING,
    phone STRING,
    city STRING,
    state STRING,
    segment STRING,
    credit_score INT,
    total_atm_spend_usd DOUBLE,
    atm_txn_count INT,
    last_atm_txn_timestamp TIMESTAMP,
    flagged_atm_txn_count INT,
    total_active_loan_balance_usd DOUBLE,
    total_loans_count INT,
    active_loan_types STRING,
    credit_risk_tier STRING,
    gold_processed_at TIMESTAMP
)
LOCATION 's3://enterprise-customer360-gold/fact_customer_360/'
TBLPROPERTIES (
    'table_type'='ICEBERG',
    'format'='parquet',
    'write_compression'='snappy'
);

-- 2. Executive Dashboard: High Value Customer 360 Breakdown
SELECT 
    customer_id,
    full_name,
    segment,
    credit_score,
    credit_risk_tier,
    total_atm_spend_usd,
    total_active_loan_balance_usd,
    (total_atm_spend_usd + total_active_loan_balance_usd) AS total_customer_relationship_value,
    active_loan_types,
    flagged_atm_txn_count
FROM customer360_db.fact_customer_360
WHERE credit_score >= 700
ORDER BY total_customer_relationship_value DESC
LIMIT 50;

-- 3. Segment Risk & Exposure Metrics
SELECT 
    segment,
    credit_risk_tier,
    COUNT(customer_id) AS total_customers,
    ROUND(AVG(credit_score), 1) AS avg_credit_score,
    ROUND(SUM(total_active_loan_balance_usd), 2) AS total_loan_exposure_usd,
    ROUND(SUM(total_atm_spend_usd), 2) AS total_atm_volume_usd,
    SUM(flagged_atm_txn_count) AS total_flagged_transactions
FROM customer360_db.fact_customer_360
GROUP BY segment, credit_risk_tier
ORDER BY segment, credit_risk_tier;
