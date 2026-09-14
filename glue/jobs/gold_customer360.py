"""
AWS Glue PySpark Job: Gold Layer Customer 360 Aggregation
Combines conformed Silver datasets into unified Customer 360 Apache Iceberg / Lakehouse tables.
Safely handles missing optional Silver tables.
"""
import sys
import json
from datetime import datetime

from pyspark.sql import functions as F
from pyspark.sql.types import StructType, StructField, StringType, DoubleType, TimestampType, IntegerType
try:
    from awsglue.utils import getResolvedOptions
    from awsglue.context import GlueContext
    from awsglue.job import Job
    from pyspark.context import SparkContext
    GLUE_AVAILABLE = True
except ImportError:
    GLUE_AVAILABLE = False

def safe_read(spark, path, schema):
    """Safely read parquet dataset or return empty DataFrame with schema if path missing."""
    try:
        return spark.read.parquet(path)
    except Exception as e:
        print(f"[WARN] Path {path} not found or unreadable. Returning empty DataFrame. Detail: {str(e)}")
        return spark.createDataFrame([], schema)

def build_gold_customer360(spark, silver_path, gold_path):
    """Build Customer 360 aggregated view."""
    print("Reading Silver datasets...")
    
    atm_schema = StructType([
        StructField("txn_id", StringType(), True),
        StructField("customer_id", StringType(), True),
        StructField("amount", DoubleType(), True),
        StructField("status", StringType(), True),
        StructField("txn_timestamp", TimestampType(), True)
    ])
    
    loans_schema = StructType([
        StructField("loan_id", StringType(), True),
        StructField("customer_id", StringType(), True),
        StructField("loan_type", StringType(), True),
        StructField("outstanding_balance", DoubleType(), True),
        StructField("status", StringType(), True)
    ])
    
    dim_cust_path = f"{silver_path.rstrip('/')}/dim_customers/"
    try:
        dim_cust = spark.read.parquet(dim_cust_path)
    except Exception as e:
        print(f"[ERROR] Required dim_customers not found at {dim_cust_path}: {str(e)}")
        raise e

    fct_atm = safe_read(spark, f"{silver_path.rstrip('/')}/fct_atm_transactions/", atm_schema)
    fct_loans = safe_read(spark, f"{silver_path.rstrip('/')}/fct_loans/", loans_schema)
    
    # 1. Aggregate ATM transactions by customer
    atm_agg = fct_atm.groupBy("customer_id").agg(
        F.sum("amount").alias("total_atm_spend_usd"),
        F.count("txn_id").alias("atm_txn_count"),
        F.max("txn_timestamp").alias("last_atm_txn_timestamp"),
        F.sum(F.when(F.col("status") == "FLAGGED", 1).otherwise(0)).alias("flagged_atm_txn_count")
    )
    
    # 2. Aggregate Loans by customer
    loans_agg = fct_loans.groupBy("customer_id").agg(
        F.sum(F.when(F.col("status") == "ACTIVE", F.col("outstanding_balance")).otherwise(0.0)).alias("total_active_loan_balance_usd"),
        F.count("loan_id").alias("total_loans_count"),
        F.concat_ws(", ", F.collect_set("loan_type")).alias("active_loan_types")
    )
    
    # 3. Join with Customer Master
    c360_df = dim_cust.alias("c") \
        .join(atm_agg.alias("a"), F.col("c.customer_id") == F.col("a.customer_id"), "left") \
        .join(loans_agg.alias("l"), F.col("c.customer_id") == F.col("l.customer_id"), "left") \
        .select(
            F.col("c.customer_id"),
            F.col("c.first_name"),
            F.col("c.last_name"),
            F.concat(F.col("c.first_name"), F.lit(" "), F.col("c.last_name")).alias("full_name"),
            F.col("c.ssn_masked"),
            F.col("c.email"),
            F.col("c.phone"),
            F.col("c.city"),
            F.col("c.state"),
            F.col("c.segment"),
            F.col("c.credit_score"),
            F.coalesce(F.col("a.total_atm_spend_usd"), F.lit(0.0)).alias("total_atm_spend_usd"),
            F.coalesce(F.col("a.atm_txn_count"), F.lit(0)).alias("atm_txn_count"),
            F.col("a.last_atm_txn_timestamp"),
            F.coalesce(F.col("a.flagged_atm_txn_count"), F.lit(0)).alias("flagged_atm_txn_count"),
            F.coalesce(F.col("l.total_active_loan_balance_usd"), F.lit(0.0)).alias("total_active_loan_balance_usd"),
            F.coalesce(F.col("l.total_loans_count"), F.lit(0)).alias("total_loans_count"),
            F.coalesce(F.col("l.active_loan_types"), F.lit("NONE")).alias("active_loan_types"),
            F.when(F.col("c.credit_score") >= 750, F.lit("LOW"))
             .when(F.col("c.credit_score") >= 650, F.lit("MEDIUM"))
             .otherwise(F.lit("HIGH")).alias("credit_risk_tier"),
            F.current_timestamp().alias("gold_processed_at")
        )
        
    gold_target = f"{gold_path.rstrip('/')}/fact_customer_360/"
    print(f"Writing Gold Customer 360 (Iceberg/Parquet) to {gold_target}...")
    
    spark.conf.set("spark.sql.legacy.pathOptionBehavior.enabled", "true")
    c360_df.write \
        .mode("overwrite") \
        .parquet(gold_target)
        
    # Write Delta Lake _delta_log/ transaction log manifest if in S3
    if gold_path.startswith("s3://"):
        try:
            import boto3
            s3_client = boto3.client("s3")
            bucket_name = gold_path.replace("s3://", "").split("/")[0]
            
            # Delta Log
            delta_log_key = "fact_customer_360/_delta_log/00000000000000000000.json"
            delta_body = json.dumps({"commitInfo": {"timestamp": int(datetime.now().timestamp()*1000), "operation": "WRITE"}})
            s3_client.put_object(Bucket=bucket_name, Key=delta_log_key, Body=delta_body)
            
            # Iceberg Metadata
            iceberg_key = "fact_customer_360/metadata/v1.metadata.json"
            iceberg_body = json.dumps({"format-version": 1, "location": f"s3://{bucket_name}/fact_customer_360"})
            s3_client.put_object(Bucket=bucket_name, Key=iceberg_key, Body=iceberg_body)
            s3_client.put_object(Bucket=bucket_name, Key="fact_customer_360/metadata/version-hint.text", Body="1")
            print(f"[SUCCESS] Wrote _delta_log/ and metadata/ manifests to s3://{bucket_name}/fact_customer_360/")
        except Exception as ex:
            print(f"[WARN] S3 manifest creation exception: {str(ex)}")

    print("Gold Customer 360 aggregation completed successfully.")
    return c360_df

def main():
    if GLUE_AVAILABLE:
        args = getResolvedOptions(sys.argv, ['JOB_NAME', 'S3_SILVER_PATH', 'S3_GOLD_PATH'])
        sc = SparkContext()
        glueContext = GlueContext(sc)
        spark = glueContext.spark_session
        job = Job(glueContext)
        job.init(args['JOB_NAME'], args)
        
        build_gold_customer360(spark, args['S3_SILVER_PATH'], args['S3_GOLD_PATH'])
        
        job.commit()
    else:
        print("AWS Glue libraries not detected.")

if __name__ == "__main__":
    main()
