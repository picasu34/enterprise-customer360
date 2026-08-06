# Enterprise Customer 360 Data Platform on AWS (Apache Kafka Architecture)
> **Enterprise-Grade Architectural Implementation & Enterprise Reference Architecture**

[![CI/CD Pipeline](https://github.com/enterprise/customer360/actions/workflows/deploy.yml/badge.svg)](https://github.com/enterprise/customer360/actions/workflows/deploy.yml)
[![AWS Infrastructure](https://img.shields.io/badge/IaC-Terraform_1.5+-5C4EE5?logo=terraform)](https://www.terraform.io/)
[![Streaming Engine](https://img.shields.io/badge/Streaming-Apache_Kafka-231F20?logo=apachekafka)](https://kafka.apache.org/)
[![Storage Format](https://img.shields.io/badge/Lakehouse-Apache_Iceberg-blue)](https://iceberg.apache.org/)
[![ETL Engine](https://img.shields.io/badge/Data_Processing-AWS_Glue_PySpark-FF9900?logo=amazonaws)](https://aws.amazon.com/glue/)

---

## 1. Complete Architecture Diagram

```plaintext
===================================================================================================================
                       REAL-TIME STREAMING INGESTION (KAFKA)
===================================================================================================================
  ATM Swipes / Credit Card Events (Python Simulator)
                         |
                         v
              Apache Kafka Cluster
           Topic: `atm-transactions`
                         |
        -----------------------------------
        |                                 |
        v                                 v
  Kafka Consumer                    Kafka Consumer / Boto3
 (Sub-Second Fraud Check)         (Micro-Batch Ingestion)
        |                                 |
        v                                 v
  Amazon DynamoDB                  S3 Bronze Bucket
(Real-Time Fraud Flags)          (Raw Parquet / JSON Storage)
        |                                 |
        -----------------------------------
                         |
                         v
                AWS Glue PySpark ETL
           (Silver Cleansing & Gold 360)
                         |
                         v
                Amazon Athena Engine
          (Serverless SQL over Iceberg)
                         |
                         v
        Power BI / Tableau / Amazon QuickSight
```

---

## 2. Service Matrix & System Responsibilities

| Service / Component | Architecture Layer | Specific Responsibility |
| :--- | :--- | :--- |
| **Apache Kafka / AWS MSK** | Real-Time Streaming | Ingests high-frequency real-time events (ATM & Credit Card swipes) on topic `atm-transactions`. |
| **Kafka Producer (`kafka_producer.py`)** | Event Simulator | Simulates real-time event publishing into Kafka cluster. |
| **Kafka Consumer (`kafka_consumer.py`)** | Stream Processor | Executes sub-second fraud detection writing to DynamoDB and micro-batch writes to S3 Bronze. |
| **Amazon S3** | Data Lakehouse Storage | Stores raw landing, Bronze (raw), Silver (cleansed), Gold (Customer 360), and Quarantine data. |
| **Amazon EventBridge** | Workflow Triggering | Listens to S3 ObjectCreated events and triggers batch orchestration schedules. |
| **AWS Lambda** | Pre-validation & Serverless | Validates file headers, executes schema checks, isolates corrupted files, and formats SNS alerts. |
| **AWS Step Functions** | Pipeline Orchestration | Orchestrates data validation, Glue job execution, quality checks, retries, and failure routing. |
| **AWS Glue (PySpark)** | Data Processing / ETL | Executes distributed PySpark transformations, CDC logic, deduplication, and customer aggregations. |
| **AWS Glue Data Quality** | Quality Control | Runs automated DQ rulesets against datasets before promoting them from Silver to Gold. |
| **AWS Lake Formation** | Governance & Access | Enforces fine-grained Column-Level (PII masking) and Row-Level security for analysts. |
| **AWS Glue Catalog** | Central Metadata | Maintains unified table schemas and partition definitions across Bronze, Silver, and Gold layers. |
| **Amazon Athena** | Serverless Query Engine | Provides fast ANSI SQL query access over Gold Apache Iceberg tables. |
| **Amazon DynamoDB** | Operational Store | Stores low-latency real-time fraud alerts produced by the Kafka streaming path. |
| **CloudWatch & SNS** | Ops & Alerting | Monitors job metrics, latency, pipeline execution state, and sends alerts on pipeline errors. |
| **Terraform & CodePipeline** | IaC & CI/CD | Automates infrastructure provisioning and codebase deployments. |

---

## 3. Python Code Snippets: Producing & Consuming Kafka Events

To test Kafka locally with Python:
```bash
pip install kafka-python
```

### A. Kafka Producer (`kafka/kafka_producer.py`)
Simulates incoming real-time ATM transactions:
```python
import json
import time
from kafka import KafkaProducer

producer = KafkaProducer(
    bootstrap_servers=['localhost:9092'],
    value_serializer=lambda v: json.dumps(v).encode('utf-8')
)

transaction = {
    "txn_id": "TXN_9901",
    "customer_id": "CUST_104",
    "amount": 250.00,
    "channel": "ATM",
    "timestamp": "2026-08-06 12:00:00"
}

producer.send('atm-transactions', transaction)
producer.flush()
print("Message sent to Kafka topic: atm-transactions")
```

### B. Kafka Consumer (`kafka/kafka_consumer.py`)
Reads messages from Kafka and dumps micro-batches to AWS S3 Bronze:
```python
import json
import boto3
from kafka import KafkaConsumer

consumer = KafkaConsumer(
    'atm-transactions',
    bootstrap_servers=['localhost:9092'],
    auto_offset_reset='earliest',
    value_deserializer=lambda m: json.loads(m.decode('utf-8'))
)

s3 = boto3.client('s3')

for message in consumer:
    txn_data = message.value
    print(f"Received transaction: {txn_data}")
    
    # Save micro-batch record directly to AWS S3 Bronze bucket ($0.00)
    s3.put_object(
        Bucket='customer360-bronze-bucket',
        Key=f"atm_stream/{txn_data['txn_id']}.json",
        Body=json.dumps(txn_data)
    )
```

---

## 4. Codebase Directory Structure

```plaintext
enterprise-customer360/
├── .github/
│   └── workflows/
│       └── deploy.yml              # CI/CD GitHub Actions Pipeline
├── infra/
│   └── terraform/                  # Infrastructure as Code
│       ├── main.tf
│       ├── variables.tf
│       ├── s3.tf
│       ├── kafka.tf                 # MSK / Kafka Cluster & DynamoDB
│       ├── lambda.tf
│       ├── step_functions.tf
│       ├── glue.tf
│       ├── lake_formation.tf
│       └── outputs.tf
├── kafka/
│   ├── kafka_producer.py           # Real-Time Event Producer Simulator
│   └── kafka_consumer.py           # Fraud Detector & S3 Ingestion Consumer
├── lambda/
│   ├── validator/
│   │   └── file_validator.py       # S3 File Validation & Schema Inspector
│   └── notifier/
│       └── sns_alert.py            # SNS Failure Messaging
├── glue/
│   ├── jobs/
│   │   ├── bronze_ingest.py        # Raw-to-Bronze PySpark Job
│   │   ├── silver_cleanse.py       # Cleansing & Deduplication PySpark Job
│   │   └── gold_customer360.py     # Customer 360 Aggregations (Iceberg)
│   └── dq_rulesets/
│       └── banking_dq_rules.json   # AWS Glue Data Quality Definitions
├── stepfunctions/
│   └── customer360_orchestrator.json # ASL State Machine Definition
├── athena/
│   └── queries/
│       ├── customer_360_view.sql   # Ad-Hoc Analytical Queries
│       └── fraud_summary.sql
├── sample_data/                    # Synthetic Datasets for Testing
│   ├── generate_sample_data.py    # Generator Script
│   ├── crm_customers.csv
│   ├── atm_transactions.json
│   └── loan_records.csv
├── tests/
│   ├── unit/
│   │   ├── test_file_validator.py
│   │   ├── test_fraud_detector.py
│   │   ├── test_kafka_streaming.py
│   │   └── test_sns_alert.py
│   └── integration/
│       └── test_medallion_etl.py
├── README.md                       # Enterprise Enterprise Project Documentation
└── Makefile                        # Build and Deployment Commands
```

---

## 5. Local Setup & Execution Instructions

### Prerequisites
- Python 3.10+
- `pip install kafka-python boto3 pandas pyarrow pytest`
- Terraform 1.5+ (optional for cloud deploy)

### Step-by-Step Run
1. **Initialize Dependencies**:
   ```bash
   make setup
   ```
2. **Run Synthetic Data Generation**:
   ```bash
   make generate-data
   ```
3. **Execute Kafka Producer & Consumer Local Simulation**:
   ```bash
   make kafka-producer
   make kafka-consumer
   ```
4. **Execute Full Test Suite**:
   ```bash
   make test
   ```

---

## 6. Enterprise Interview Delivery Frame

When asked about this project in your interview, use this executive pitch:

> *"For a retail banking engagement, I architected an event-driven Enterprise Customer 360 Data Lakehouse on AWS using Apache Kafka for real-time streaming alongside an hourly batch Medallion pipeline. High-velocity ATM and Credit Card transactions are published into an Apache Kafka cluster on topic `atm-transactions`. A Python Kafka consumer performs sub-second fraud detection, persisting high-velocity velocity alerts directly into Amazon DynamoDB while dumping micro-batch records into S3 Bronze. Batch CRM and loan data drop into S3, triggering AWS Step Functions and AWS Glue PySpark ETL pipelines. We enforced pre-validation to isolate corrupted files into quarantine buckets, embedded AWS Glue Data Quality checks, and structured our data lake using the Medallion Architecture. Gold layer datasets were optimized in Apache Iceberg format, allowing business teams to run ad-hoc queries via Amazon Athena at a fraction of traditional data warehouse costs. The platform was secured using AWS Lake Formation for PII masking and deployed end-to-end via Terraform and GitHub Actions."*
