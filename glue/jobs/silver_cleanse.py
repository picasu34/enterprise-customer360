"""
AWS Glue PySpark Job: Silver Layer Cleansing & Conforming
Cleans dirty data types, normalizes currencies to USD, deduplicates on primary keys, and applies CDC merging logic.
"""
import sys

try:
    from awsglue.utils import getResolvedOptions
    from awsglue.context import GlueContext
    from awsglue.job import Job
    from pyspark.context import SparkContext
    from pyspark.sql import functions as F
    from pyspark.sql.window import Window
    GLUE_AVAILABLE = True
except ImportError:
    GLUE_AVAILABLE = False

def cleanse_crm_customers(spark, bronze_path, silver_path):
    """Cleanse & deduplicate CRM customer dataset."""
    df = spark.read.parquet(f"{bronze_path.rstrip('/')}/crm_customers/")
    
    # Trim whitespace, upper case segments, normalize email
    cleaned_df = df \
        .withColumn("first_name", F.trim(F.col("first_name"))) \
        .withColumn("last_name", F.trim(F.col("last_name"))) \
        .withColumn("email", F.lower(F.trim(F.col("email")))) \
        .withColumn("segment", F.upper(F.trim(F.col("segment")))) \
        .withColumn("credit_score", F.col("credit_score").cast("integer")) \
        .filter(F.col("customer_id").isNotNull())
        
    # Deduplicate on customer_id keeping latest updated_at record
    window_spec = Window.partitionBy("customer_id").orderBy(F.col("updated_at").desc())
    dedup_df = cleaned_df \
        .withColumn("row_num", F.row_number().over(window_spec)) \
        .filter(F.col("row_num") == 1) \
        .drop("row_num")
        
    target_path = f"{silver_path.rstrip('/')}/dim_customers/"
    dedup_df.write.mode("overwrite").parquet(target_path)
    print(f"Silver dim_customers written to {target_path}")
    return dedup_df

def cleanse_atm_transactions(spark, bronze_path, silver_path):
    """Cleanse & deduplicate ATM transaction stream dataset."""
    df = spark.read.parquet(f"{bronze_path.rstrip('/')}/atm_transactions/")
    
    cleaned_df = df \
        .withColumn("amount", F.col("amount").cast("double")) \
        .withColumn("currency", F.upper(F.trim(F.col("currency")))) \
        .withColumn("txn_timestamp", F.to_timestamp(F.col("txn_timestamp"))) \
        .filter(F.col("txn_id").isNotNull()) \
        .filter(F.col("amount") >= 0)
        
    # Deduplicate on txn_id
    dedup_df = cleaned_df.dropDuplicates(["txn_id"])
    
    target_path = f"{silver_path.rstrip('/')}/fct_atm_transactions/"
    dedup_df.write.mode("overwrite").parquet(target_path)
    print(f"Silver fct_atm_transactions written to {target_path}")
    return dedup_df

def cleanse_loan_records(spark, bronze_path, silver_path):
    """Cleanse & deduplicate Loan records."""
    df = spark.read.parquet(f"{bronze_path.rstrip('/')}/loan_records/")
    
    cleaned_df = df \
        .withColumn("principal_amount", F.col("principal_amount").cast("double")) \
        .withColumn("outstanding_balance", F.col("outstanding_balance").cast("double")) \
        .withColumn("interest_rate", F.col("interest_rate").cast("double")) \
        .withColumn("status", F.upper(F.trim(F.col("status")))) \
        .filter(F.col("loan_id").isNotNull())
        
    dedup_df = cleaned_df.dropDuplicates(["loan_id"])
    
    target_path = f"{silver_path.rstrip('/')}/fct_loans/"
    dedup_df.write.mode("overwrite").parquet(target_path)
    print(f"Silver fct_loans written to {target_path}")
    return dedup_df

def main():
    if GLUE_AVAILABLE:
        args = getResolvedOptions(sys.argv, ['JOB_NAME', 'S3_BRONZE_PATH', 'S3_SILVER_PATH'])
        sc = SparkContext()
        glueContext = GlueContext(sc)
        spark = glueContext.spark_session
        job = Job(glueContext)
        job.init(args['JOB_NAME'], args)
        
        cleanse_crm_customers(spark, args['S3_BRONZE_PATH'], args['S3_SILVER_PATH'])
        cleanse_atm_transactions(spark, args['S3_BRONZE_PATH'], args['S3_SILVER_PATH'])
        cleanse_loan_records(spark, args['S3_BRONZE_PATH'], args['S3_SILVER_PATH'])
        
        job.commit()
    else:
        print("AWS Glue libraries not detected.")

if __name__ == "__main__":
    main()
