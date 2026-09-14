"""
Script to create Doc_12_Ultimate_Enterprise_Project_Master_Guide.docx containing the full
Ultimate Enterprise-Grade AWS Data Engineering Project Master Guide.
Saved in D:\\Deloitte_Mock_Interview\\
"""
import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

OUTPUT_FILE = r"D:\Deloitte_Mock_Interview\Doc_12_Ultimate_Enterprise_Project_Master_Guide.docx"

doc = docx.Document()
for section in doc.sections:
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)

# Title
p_title = doc.add_paragraph()
r_title = p_title.add_run("Ultimate Enterprise-Grade AWS Data Engineering Project Master Guide")
r_title.font.name = 'Arial'
r_title.font.size = Pt(20)
r_title.font.bold = True
r_title.font.color.rgb = RGBColor(0, 51, 102)

p_sub = doc.add_paragraph()
r_sub = p_sub.add_run("Complete End-to-End Enterprise Project Explanation, Data Flow, Transformation Logic, & Interview Cracker Q&As")
r_sub.font.name = 'Arial'
r_sub.font.size = Pt(12)
r_sub.font.italic = True
r_sub.font.color.rgb = RGBColor(100, 100, 100)

doc.add_paragraph().paragraph_format.space_after = Pt(12)

def add_heading_1(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(text)
    r.font.name = 'Arial'
    r.font.size = Pt(15)
    r.font.bold = True
    r.font.color.rgb = RGBColor(0, 51, 102)

def add_heading_2(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(text)
    r.font.name = 'Arial'
    r.font.size = Pt(12.5)
    r.font.bold = True
    r.font.color.rgb = RGBColor(0, 102, 153)

def add_paragraph(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(text)
    r.font.name = 'Arial'
    r.font.size = Pt(10.5)
    r.font.color.rgb = RGBColor(40, 40, 40)

def add_bullet(text, bold_prefix=""):
    p = doc.add_paragraph(style='List Bullet')
    p.paragraph_format.space_after = Pt(4)
    if bold_prefix:
        r_b = p.add_run(bold_prefix + " ")
        r_b.font.name = 'Arial'
        r_b.font.size = Pt(10.5)
        r_b.font.bold = True
        r_b.font.color.rgb = RGBColor(0, 51, 102)
    r = p.add_run(text)
    r.font.name = 'Arial'
    r.font.size = Pt(10.5)
    r.font.color.rgb = RGBColor(40, 40, 40)

def add_qa(q_num, question, answer):
    p_q = doc.add_paragraph()
    p_q.paragraph_format.space_before = Pt(12)
    p_q.paragraph_format.space_after = Pt(4)
    r_q = p_q.add_run(f"Q{q_num}: {question}")
    r_q.font.name = 'Arial'
    r_q.font.size = Pt(11)
    r_q.font.bold = True
    r_q.font.color.rgb = RGBColor(180, 40, 40)
    
    p_a = doc.add_paragraph()
    p_a.paragraph_format.space_after = Pt(8)
    r_a = p_a.add_run(f"Answer: {answer}")
    r_a.font.name = 'Arial'
    r_a.font.size = Pt(10.5)
    r_a.font.color.rgb = RGBColor(30, 30, 30)

# Section 1: Enterprise Project Pitch
add_heading_1("1. Enterprise Project Pitch (Speak This in Your Interview)")

add_bullet("Enterprise Real-Time Financial Transactions & Customer 360 Medallion Data Platform", "Project Name:")

add_heading_2("Project Pitch (2-Minute Executive Summary)")
add_paragraph("In my enterprise project, I architected and implemented a Dual-Path Customer 360 & Real-Time Fraud Prevention Platform processing over 10 million daily banking transactions across ATM swipes, credit card events, CRM customer masters, and loan datasets.")
add_paragraph("The architecture features two unified pipelines:")
add_bullet("Python event producers, Apache Kafka, serverless AWS Lambda stream processing with velocity/spatial fraud math, Amazon DynamoDB for sub-second fraud alerts, and S3 Bronze micro-batch storage.", "1. Real-Time Streaming Path:")
add_bullet("AWS Step Functions orchestration, AWS Glue 4.0 (PySpark) for Bronze/Silver/Gold transformations, AWS Glue Data Quality (DQDL), AWS Lake Formation governance, and Amazon Athena serverless SQL over S3 Apache Iceberg tables.", "2. Hourly Batch Medallion Path:")
add_paragraph("The entire infrastructure is 100% automated using Terraform IaC and GitHub Actions CI/CD.")

# Section 2: End-to-End Architecture
add_heading_1("2. End-to-End Architecture & Dual-Path Data Flow")

add_heading_2("A. Real-Time Streaming Sub-Pipeline")
add_bullet("Python simulator emitting JSON events with txn_id, customer_id, amount, channel, city, latitude, longitude, timestamp to Kafka topic `atm-transactions`.", "1. Event Stream Producers:")
add_bullet("Executes real-time velocity (amount > $1000) and Haversine spatial distance (distance > 500km in < 10 mins) fraud checks.", "2. AWS Lambda Stream Processor:")
add_bullet("Sub-second fraud flags written to DynamoDB `fraud_alerts_db` with Global Secondary Index (`CustomerIndex`) for instant customer alert history lookup.", "3. DynamoDB Operational Store:")
add_bullet("Raw transaction records persisted asynchronously into S3 Bronze Bucket (`s3://...-bronze/atm_stream/`).", "4. S3 Micro-Batch Ingestion:")

add_heading_2("B. Hourly Batch Medallion Sub-Pipeline")
add_bullet("CRM Customer Master and Loan CSV/JSON files land in S3 Landing Bucket (`s3://...-landing/data/`).", "1. Landing Zone:")
add_bullet("AWS Step Functions state machine (`customer360-orchestrator`) triggers `file_validator` Lambda to verify header schema and null limits.", "2. Pre-Validation:")
add_bullet("Standardizes landing data into Snappy Parquet files in S3 Bronze partitioned by ingestion_date.", "3. Bronze Ingestion Glue PySpark Job:")
add_bullet("Uses PySpark Window functions (Window.partitionBy('customer_id').orderBy(F.col('updated_at').desc())) to deduplicate on primary keys, cleanse dirty strings, and mask SSN PII into S3 Silver.", "4. Silver Cleansing Glue PySpark Job:")
add_bullet("Evaluates DQDL ruleset (BankingDataQualityRuleset) ensuring uniqueness and completeness > 95%.", "5. Glue Data Quality Evaluation:")
add_bullet("Left-joins conformed Silver Customer, ATM, and Loan datasets into Gold Apache Iceberg tables (`fact_customer_360`), deriving credit risk tiers (LOW, MEDIUM, HIGH).", "6. Gold Customer 360 Glue PySpark Job:")
add_bullet("Ad-hoc serverless SQL queries executed via Amazon Athena with partition pruning.", "7. Serving Analytics:")

# Section 3: Deep-Dive Transformation Logic
add_heading_1("3. Deep-Dive Transformation Logic per Layer")

add_heading_2("Layer 1: S3 Landing & Pre-Validation")
add_paragraph("Lambda validator verifies CSV headers, ensures null ratios in customer_id are under 5%, and routes corrupted files to Quarantine bucket.")

add_heading_2("Layer 2: Bronze Ingestion (Glue PySpark: bronze_ingest.py)")
add_paragraph("Converts raw files to Snappy Parquet, enriching each record with ingestion_timestamp, source_system, batch_id, and ingestion_date partition.")

add_heading_2("Layer 3: Silver Cleansing & Conforming (Glue PySpark: silver_cleanse.py)")
add_paragraph("Applies PySpark Window deduplication partitioning by customer_id and ordering by updated_at descending. Applies PII SSN masking using concat('***-**-', substring(ssn, 8, 4)).")

add_heading_2("Layer 4: Data Quality Evaluation (Glue DQDL)")
add_paragraph("Ruleset BankingDataQualityRuleset defined in DQDL: Rules [ Completeness 'customer_id' > 0.95, IsUnique 'customer_id', ColumnDataType 'customer_id' = 'STRING' ].")

add_heading_2("Layer 5: Gold Aggregation & Apache Iceberg (Glue PySpark: gold_customer360.py)")
add_paragraph("Joins dim_customers with aggregated ATM spend and Loan balances. Computes credit_risk_tier (LOW for score >= 750, MEDIUM for score >= 650, HIGH otherwise) and writes to Apache Iceberg format.")

# Section 4: Top 10 Core Project Q&As
add_heading_1("4. Top 10 Core Project Technical Interview Questions & Answers")

add_qa(1, "Walk me through your most complex AWS project.",
       "I architected an Enterprise Customer 360 & Real-Time Fraud Prevention platform on AWS. It uses a dual-path pipeline: real-time ATM transactions streaming via Kafka and AWS Lambda into DynamoDB for sub-second fraud detection, alongside an hourly batch Medallion Lakehouse pipeline using S3, Glue PySpark, Step Functions, Lake Formation, and Athena Iceberg tables.")

add_qa(2, "Why did you choose a Medallion Architecture (Bronze -> Silver -> Gold)?",
       "Bronze preserves raw immutable ingestion files for auditability. Silver serves as the cleansed, deduplicated single source of truth. Gold contains aggregated, business-ready Apache Iceberg tables optimized for analytical queries in Athena.")

add_qa(3, "How do you handle real-time fraud detection alongside batch processing?",
       "Real-time fraud checks run in AWS Lambda using velocity thresholding and Haversine spatial distance math, writing sub-second alerts to DynamoDB. The raw stream events are micro-batched into S3 Bronze, where the hourly Glue pipeline aggregates transaction metrics into the Gold Customer 360 profile.")

add_qa(4, "How do you perform deduplication in PySpark without crashing memory?",
       "We use Spark Window functions partitioning by primary key (customer_id) and ordering by update timestamp descending, filtering for row_number == 1. This handles duplicate records across CDC batches efficiently across Spark partitions.")

add_qa(5, "How do you enforce Data Quality in your pipeline?",
       "We use AWS Glue Data Quality with DQDL rulesets (BankingDataQualityRuleset) evaluated via Step Functions (startDataQualityRulesetEvaluationRun). If Data Quality validation passes, execution continues to Gold; if it fails, it routes to an SNS alert Lambda.")

add_qa(6, "How does AWS Step Functions orchestrate Glue jobs and handle failure retries?",
       "Step Functions executes tasks synchronously using glue:startJobRun.sync. We configure Retry blocks with exponential backoff for transient capacity errors, and Catch blocks that capture error details and invoke an SNS notification Lambda.")

add_qa(7, "What is the benefit of Apache Iceberg over standard Parquet in S3?",
       "Apache Iceberg brings ACID transactions, schema evolution (adding/renaming columns without rewriting tables), time-travel queries, and row-level UPDATE/DELETE operations to S3 data lakes.")

add_qa(8, "How do you secure PII data in Lake Formation and IAM?",
       "We mask SSN numbers in Silver, enforce S3 Server-Side Encryption (AES256), and use Lake Formation Tag-Based Access Control (TBAC) with LF-Tags (PII, Confidential) to restrict column-level access to authorized IAM roles.")

add_qa(9, "How do you manage infrastructure deployments across environments?",
       "We use 100% Terraform IaC (s3.tf, glue.tf, lambda.tf, step_functions.tf) with state locking in DynamoDB, integrated with GitHub Actions (.github/workflows/deploy.yml) for automated linting, unit testing, and script deployment.")

add_qa(10, "What is the significance of iam:PassRole in Step Functions and Glue?",
       "Step Functions requires iam:PassRole permission to pass the Glue execution IAM role (aws_iam_role.glue_exec_role) when calling Glue APIs like startDataQualityRulesetEvaluationRun. Without it, AWS returns an AccessDeniedException.")

# Section 5: Bonus Crack-The-Interview Q&As
add_heading_1("5. Bonus 'Must-Know' Questions to Crack Tricky Scenario Rounds")

add_qa(11, "How do you diagnose and fix PySpark Out of Memory (OOM) errors?",
       "OOM occurs when driver memory or executor overhead memory is exceeded. Solutions: 1) Increase spark.executor.memoryOverhead (to 20%). 2) Avoid .collect() on large datasets. 3) Replace Python UDFs with native PySpark vectorized functions. 4) Use repartition() to balance partition sizes.")

add_qa(12, "How do you solve the S3 Small File Problem?",
       "Direct Spark reads on millions of 1KB files cause S3 GET throttling and driver bottlenecks. Solutions: Use Glue reader options groupFiles: inPartition / groupSize to merge small files into optimal split chunks, or run Apache Iceberg rewrite_data_files compaction.")

add_qa(13, "How do you handle Data Skew during Spark Joins?",
       "Data skew occurs when one partition gets significantly more keys (e.g. nulls or popular customer IDs), stalling a single executor. Solutions: 1) Filter out null keys before join. 2) Broadcast small dimension tables using broadcast(dim_df). 3) Apply key salting (concat(key, '_', random_int)).")

add_qa(14, "How do you handle GDPR 'Right to be Forgotten' (Row Deletion) on S3?",
       "Standard Parquet requires rewriting an entire partition to delete one record. With Apache Iceberg in Gold, we execute row-level DELETE FROM table WHERE customer_id = 'X' using positional delete files without rewriting the historical dataset.")

add_qa(15, "Why choose AWS Glue over EMR?",
       "AWS Glue is serverless, auto-scales DPUs on demand, costs $0 when idle, and requires zero cluster maintenance—ideal for batch/event-driven ETL. EMR is preferred for persistent 24/7 custom open-source clusters (Flink, Presto, HBase) requiring low-level EC2/HDFS tuning.")

doc.save(OUTPUT_FILE)
print("Successfully generated Doc 12!")
