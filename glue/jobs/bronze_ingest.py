"""
AWS Glue PySpark Job: Bronze Layer Ingestion
Standardizes raw landing datasets (CSV/JSON/Parquet) into Parquet format with operational metadata.
"""
import sys
from datetime import datetime

from pyspark.sql import functions as F
try:
    from awsglue.utils import getResolvedOptions
    from awsglue.context import GlueContext
    from awsglue.job import Job
    from pyspark.context import SparkContext
    GLUE_AVAILABLE = True
except ImportError:
    GLUE_AVAILABLE = False

def run_bronze_ingestion_pyspark(spark, landing_path, bronze_path, dataset_name):
    """
    Standard PySpark Bronze layer standardization.
    """
    # Determine format and allow local paths for testing
    if not landing_path.startswith("s3://") and not landing_path.startswith("file://") and not os.path.isabs(landing_path):
        landing_path = f"s3://enterprise-customer360-landing-dev-fz270l/{landing_path.lstrip('/')}"

    print(f"Reading raw landing data from {landing_path} for dataset {dataset_name}...")
    
    # Determine format
    if landing_path.endswith(".json"):
        df = spark.read.option("multiline", "true").json(landing_path)
    elif landing_path.endswith(".csv"):
        df = spark.read.option("header", "true").option("inferSchema", "true").csv(landing_path)
    else:
        df = spark.read.parquet(landing_path)
        
    batch_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    ingest_date = datetime.now().strftime("%Y-%m-%d")
    
    enriched_df = df \
        .withColumn("ingestion_timestamp", F.current_timestamp()) \
        .withColumn("source_system", F.lit(dataset_name)) \
        .withColumn("batch_id", F.lit(batch_id)) \
        .withColumn("ingestion_date", F.lit(ingest_date))
        
    output_target = f"{bronze_path.rstrip('/')}/{dataset_name}/"
    print(f"Writing Bronze Parquet datasets to {output_target} partitioned by ingestion_date...")
    
    enriched_df.write \
        .mode("overwrite") \
        .partitionBy("ingestion_date") \
        .parquet(output_target)
        
    print("Bronze Ingestion completed successfully.")
    return enriched_df

def main():
    if GLUE_AVAILABLE:
        args = getResolvedOptions(sys.argv, ['JOB_NAME', 'S3_LANDING_PATH', 'S3_BRONZE_PATH', 'DATASET_NAME'])
        sc = SparkContext()
        glueContext = GlueContext(sc)
        spark = glueContext.spark_session
        job = Job(glueContext)
        job.init(args['JOB_NAME'], args)
        
        run_bronze_ingestion_pyspark(
            spark,
            args['S3_LANDING_PATH'],
            args['S3_BRONZE_PATH'],
            args['DATASET_NAME']
        )
        
        job.commit()
    else:
        print("AWS Glue libraries not detected. Run script in Glue PySpark environment or via integration test runner.")

if __name__ == "__main__":
    main()
