"""
Apache Airflow DAG: Enterprise Customer 360 Medallion Pipeline Orchestrator
Target Platform: Amazon Managed Workflows for Apache Airflow (AWS MWAA)
Schedules, monitors, and manages S3 sensors, Lambda validators, Glue 4.0 jobs, and Glue Data Quality.
"""
from datetime import datetime, timedelta
import json

from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.empty import EmptyOperator
from airflow.providers.amazon.aws.sensors.s3 import S3KeySensor
from airflow.providers.amazon.aws.operators.lambda_function import LambdaInvokeFunctionOperator
from airflow.providers.amazon.aws.operators.glue import GlueJobOperator
from airflow.providers.amazon.aws.operators.sns import SnsPublishOperator
import boto3

# Default Arguments for AWS MWAA Airflow Tasks
default_args = {
    'owner': 'Enterprise-Data-Engineering',
    'depends_on_past': False,
    'start_date': datetime(2026, 1, 1),
    'email_on_failure': True,
    'email_on_retry': False,
    'retries': 3,
    'retry_delay': timedelta(minutes=5),
    'execution_timeout': timedelta(hours=2)
}

def evaluate_glue_data_quality(**context):
    """Invoke AWS Glue Data Quality Evaluation Run via boto3."""
    glue_client = boto3.client('glue', region_name='us-east-1')
    response = glue_client.start_data_quality_ruleset_evaluation_run(
        DataSource={
            'GlueTable': {
                'DatabaseName': 'customer360_db',
                'TableName': 'dim_customers'
            }
        },
        Role='arn:aws:iam::621936121166:role/enterprise-customer360-glue-role-dev',
        RulesetNames=['BankingDataQualityRuleset']
    )
    run_id = response['RunId']
    print(f"Started Glue Data Quality Evaluation RunId: {run_id}")
    context['ti'].xcom_push(key='dq_run_id', value=run_id)
    return run_id

# Airflow DAG Definition
with DAG(
    dag_id='customer360_medallion_pipeline_v1',
    default_args=default_args,
    description='Orchestrates S3 Landing -> Glue Bronze -> Silver -> Glue DQDL -> Gold Iceberg Lakehouse',
    schedule_interval='0 2 * * *', # 2:00 AM UTC Daily
    catchup=False,
    tags=['production', 'medallion', 'customer360', 'mwaa']
) as dag:

    start_node = EmptyOperator(task_id='start_pipeline')

    # Task 1: Sense incoming S3 landing file
    sense_landing_file = S3KeySensor(
        task_id='sense_landing_file',
        bucket_name='enterprise-customer360-landing-dev-fz270l',
        bucket_key='crm_customers.csv',
        wildcard_match=False,
        timeout=3600,
        poke_interval=60,
        mode='reschedule'
    )

    # Task 2: Validate file headers via Lambda
    validate_file_header = LambdaInvokeFunctionOperator(
        task_id='validate_file_header',
        function_name='enterprise-customer360-file-validator-dev',
        payload=json.dumps({
            "bucket": "enterprise-customer360-landing-dev-fz270l",
            "key": "crm_customers.csv"
        })
    )

    # Task 3: Trigger Glue Bronze Ingestion Job
    run_bronze_ingestion = GlueJobOperator(
        task_id='run_bronze_ingestion',
        job_name='enterprise-customer360-bronze-ingest-dev',
        script_args={
            '--S3_LANDING_PATH': 's3://enterprise-customer360-landing-dev-fz270l/crm_customers.csv',
            '--S3_BRONZE_PATH': 's3://enterprise-customer360-bronze-dev-fz270l/',
            '--DATASET_NAME': 'crm_customers'
        },
        wait_for_completion=True
    )

    # Task 4: Trigger Glue Silver Cleansing & CDC Job
    run_silver_cleansing = GlueJobOperator(
        task_id='run_silver_cleansing',
        job_name='enterprise-customer360-silver-cleanse-dev',
        script_args={
            '--S3_BRONZE_PATH': 's3://enterprise-customer360-bronze-dev-fz270l/',
            '--S3_SILVER_PATH': 's3://enterprise-customer360-silver-dev-fz270l/'
        },
        wait_for_completion=True
    )

    # Task 5: Evaluate AWS Glue Data Quality (DQDL) Ruleset
    evaluate_dq_ruleset = PythonOperator(
        task_id='evaluate_dq_ruleset',
        python_callable=evaluate_glue_data_quality
    )

    # Task 6: Trigger Glue Gold Customer 360 Aggregation Job
    run_gold_customer360 = GlueJobOperator(
        task_id='run_gold_customer360',
        job_name='enterprise-customer360-gold-customer360-dev',
        script_args={
            '--S3_SILVER_PATH': 's3://enterprise-customer360-silver-dev-fz270l/',
            '--S3_GOLD_PATH': 's3://enterprise-customer360-gold-dev-fz270l/'
        },
        wait_for_completion=True
    )

    # Task 7: Send SNS Success Notification
    notify_pipeline_success = SnsPublishOperator(
        task_id='notify_pipeline_success',
        target_arn='arn:aws:sns:us-east-1:621936121166:enterprise-customer360-alerts-dev',
        message='Customer 360 Medallion Pipeline completed successfully in AWS MWAA!',
        subject='[SUCCESS] Customer 360 Airflow Pipeline'
    )

    end_node = EmptyOperator(task_id='end_pipeline')

    # Define DAG Task Dependencies
    start_node >> sense_landing_file >> validate_file_header >> run_bronze_ingestion >> run_silver_cleansing >> evaluate_dq_ruleset >> run_gold_customer360 >> notify_pipeline_success >> end_node
