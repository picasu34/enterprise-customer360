"""
Script to generate 10 comprehensive Word (.docx) documents for Senior AWS Data Engineer Interview Preparation aligned with the Deloitte JD.
Saves documents into D:\\Deloitte_Mock_Interview\\
"""
import os
import sys
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

OUTPUT_DIR = r"D:\Deloitte_Mock_Interview"

def create_styled_document(title, subtitle):
    doc = docx.Document()
    
    # Page Margins
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)
        
    # Title
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    r_title = p_title.add_run(title)
    r_title.font.name = 'Arial'
    r_title.font.size = Pt(22)
    r_title.font.bold = True
    r_title.font.color.rgb = RGBColor(0, 51, 102) # Dark Navy
    
    # Subtitle
    p_sub = doc.add_paragraph()
    r_sub = p_sub.add_run(subtitle)
    r_sub.font.name = 'Arial'
    r_sub.font.size = Pt(12)
    r_sub.font.italic = True
    r_sub.font.color.rgb = RGBColor(100, 100, 100)
    
    doc.add_paragraph().paragraph_format.space_after = Pt(12)
    return doc

def add_heading_1(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(text)
    r.font.name = 'Arial'
    r.font.size = Pt(16)
    r.font.bold = True
    r.font.color.rgb = RGBColor(0, 51, 102)

def add_heading_2(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(text)
    r.font.name = 'Arial'
    r.font.size = Pt(13)
    r.font.bold = True
    r.font.color.rgb = RGBColor(0, 102, 153)

def add_paragraph(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(text)
    r.font.name = 'Arial'
    r.font.size = Pt(11)
    r.font.color.rgb = RGBColor(40, 40, 40)
    return p

def add_bullet(doc, text, bold_prefix=""):
    p = doc.add_paragraph(style='List Bullet')
    p.paragraph_format.space_after = Pt(4)
    if bold_prefix:
        r_b = p.add_run(bold_prefix + " ")
        r_b.font.name = 'Arial'
        r_b.font.size = Pt(11)
        r_b.font.bold = True
        r_b.font.color.rgb = RGBColor(0, 51, 102)
    r = p.add_run(text)
    r.font.name = 'Arial'
    r.font.size = Pt(11)
    r.font.color.rgb = RGBColor(40, 40, 40)

def add_qa_block(doc, q_num, question, answer):
    p_q = doc.add_paragraph()
    p_q.paragraph_format.space_before = Pt(12)
    p_q.paragraph_format.space_after = Pt(4)
    r_q = p_q.add_run(f"Q{q_num}: {question}")
    r_q.font.name = 'Arial'
    r_q.font.size = Pt(11.5)
    r_q.font.bold = True
    r_q.font.color.rgb = RGBColor(180, 40, 40) # Crimson Question
    
    p_a = doc.add_paragraph()
    p_a.paragraph_format.space_after = Pt(8)
    r_a = p_a.add_run(f"Answer: {answer}")
    r_a.font.name = 'Arial'
    r_a.font.size = Pt(10.5)
    r_a.font.color.rgb = RGBColor(30, 30, 30)

# =========================================================================
# DOC 1: Project Architecture Overview & Pitch
# =========================================================================
def generate_doc1():
    doc = create_styled_document("Document 1: Enterprise Customer 360 Architecture Overview & Project Pitch", "Deloitte AWS Senior Data Engineer Interview Preparation Guide")
    
    add_heading_1(doc, "1. How to Pitch This Project in Interviews")
    add_paragraph(doc, "When asked 'Walk me through your most complex AWS project', deliver this structured pitch:")
    add_bullet(doc, "I designed and implemented an Enterprise Customer 360 & Real-Time Fraud Prevention Platform on AWS processing sub-second ATM/Credit Card transactions alongside batch CRM/Loan datasets.", "Executive Summary:")
    add_bullet(doc, "Dual-path streaming & batch ingestion handling over 10M daily events with sub-second fraud detection latency and medallion lakehouse storage.", "Scale & Volume:")
    add_bullet(doc, "Kafka / Serverless Lambda stream processor, DynamoDB operational alert store, AWS Glue PySpark ETL, Step Functions state machine orchestration, Lake Formation governance, S3 Medallion Lakehouse (Parquet/Iceberg), and Athena serverless SQL.", "Tech Stack:")

    add_heading_1(doc, "2. High-Level System Flow & Logic")
    add_heading_2(doc, "A. Real-Time Streaming Sub-Pipeline")
    add_bullet(doc, "ATM swipes and credit card events are generated in Python simulators and pushed to Apache Kafka topic `atm-transactions`.", "1. Event Producers:")
    add_bullet(doc, "AWS Lambda stream processor executes real-time velocity & spatial distance fraud checks against incoming events.", "2. Fraud Processor:")
    add_bullet(doc, "Anomalous transactions (e.g. >$1000 spend or >500km location velocity jump) are flagged in DynamoDB `fraud_alerts_db` in under 150ms.", "3. Alert Storage:")
    add_bullet(doc, "Raw stream batches are persisted asynchronously into S3 Bronze Bucket (`s3://...-bronze/atm_stream/`).", "4. Micro-Batch Storage:")

    add_heading_2(doc, "B. Hourly Batch Medallion Sub-Pipeline")
    add_bullet(doc, "CSV/JSON batch datasets (CRM Customer Master, Loan Records) land in `s3://...-landing/data/`.", "1. Landing Zone:")
    add_bullet(doc, "AWS Step Functions triggers `file_validator` Lambda to verify file schema, row counts, and null thresholds.", "2. Pre-Validation:")
    add_bullet(doc, "Standardizes landing data into compressed Snappy Parquet files in S3 Bronze.", "3. Bronze Ingestion Glue Job:")
    add_bullet(doc, "Deduplicates on primary keys, cleanses dirty strings, converts timestamp formats, and applies CDC merging into S3 Silver.", "4. Silver Cleansing Glue Job:")
    add_bullet(doc, "Executes DQDL ruleset (`BankingDataQualityRuleset`) ensuring uniqueness and completeness.", "5. Glue Data Quality:")
    add_bullet(doc, "Joins Silver Customer, ATM, and Loan datasets into unified Customer 360 Apache Iceberg tables in S3 Gold.", "6. Gold Customer 360 Glue Job:")

    add_heading_1(doc, "3. Interview Q&A Mapped to Architecture")
    add_qa_block(doc, 1, "Why did you choose a Medallion Architecture (Bronze -> Silver -> Gold)?", 
                 "Bronze preserves immutable raw ingestion data for auditability and re-processing. Silver acts as the single source of truth with conformed schemas and deduplication. Gold provides business-level aggregates (Customer 360, Risk Tiers) optimized for Athena and reporting tools.")
    add_qa_block(doc, 2, "How do you handle real-time vs batch datasets joining in Gold?", 
                 "Real-time stream data is micro-batched into S3 Bronze. In the Silver layer, streaming ATM transactions are aggregated by customer_id and left-joined with static CRM customer dimension tables in Gold.")
    
    doc.save(os.path.join(OUTPUT_DIR, "Doc_1_Project_Architecture_Overview.docx"))
    print("Generated Doc 1")

# =========================================================================
# DOC 2: AWS Glue PySpark Masterclass
# =========================================================================
def generate_doc2():
    doc = create_styled_document("Document 2: AWS Glue & PySpark ETL Deep-Dive Masterclass", "Deloitte AWS Senior Data Engineer Interview Preparation Guide")
    
    add_heading_1(doc, "1. PySpark Transformation Logic in Bronze, Silver, and Gold")
    add_paragraph(doc, "Detailed breakdown of the 3 PySpark Glue ETL scripts in the platform:")
    
    add_heading_2(doc, "Bronze Ingestion Job (bronze_ingest.py)")
    add_bullet(doc, "Reads CSV/JSON/Parquet from S3 Landing using `spark.read.option('header', 'true').csv()`.", "Reader Logic:")
    add_bullet(doc, "Appends `ingestion_timestamp`, `source_system`, `batch_id`, and `ingestion_date` columns.", "Enrichment:")
    add_bullet(doc, "Writes Parquet format partitioned by `ingestion_date` using `.write.mode('overwrite').parquet()`.", "Writer Logic:")

    add_heading_2(doc, "Silver Cleansing Job (silver_cleanse.py)")
    add_bullet(doc, "Uses Spark Window functions `Window.partitionBy('customer_id').orderBy(F.col('updated_at').desc())` with `F.row_number()` to eliminate duplicates.", "Deduplication:")
    add_bullet(doc, "Applies `F.trim()`, `F.lower()`, and `F.to_timestamp()` to normalize dirty string inputs.", "Data Cleansing:")
    add_bullet(doc, "Safely handles missing optional sub-paths using try-except guards.", "Resilience:")

    add_heading_2(doc, "Gold Customer 360 Job (gold_customer360.py)")
    add_bullet(doc, "Aggregates ATM transactions (`sum(amount)`, `count(txn_id)`) and Loan balances by `customer_id`.", "Aggregations:")
    add_bullet(doc, "Performs Left Outer Joins on `dim_customers` to maintain 100% customer master integrity.", "Joins:")
    add_bullet(doc, "Derives `credit_risk_tier` using `F.when(credit_score >= 750, 'LOW').when(credit_score >= 650, 'MEDIUM').otherwise('HIGH')`.", "Business Rules:")

    add_heading_1(doc, "2. Glue Data Quality DQDL Integration")
    add_paragraph(doc, "AWS Glue Data Quality ruleset `BankingDataQualityRuleset` defined using DQDL:")
    add_bullet(doc, "Rules [ Completeness 'customer_id' > 0.95, IsUnique 'customer_id', ColumnDataType 'customer_id' = 'STRING' ]", "DQDL Syntax:")
    
    add_heading_1(doc, "3. PySpark & Glue Interview Q&A")
    add_qa_block(doc, 1, "How do you optimize Glue Job startup time and DPU utilization?", 
                 "We configure G.1X worker types with 2 DPU capacity for micro-batches, set Glue version 4.0 for Spark 3.3 fast startup times, and enable Glue Auto-Scaling to dynamically allocate DPU workers based on workload volume.")
    add_qa_block(doc, 2, "What is the difference between repartition() and coalesce() in PySpark?", 
                 "repartition(N) performs a full shuffle across the cluster to evenly redistribute data into N partitions. coalesce(N) avoids a full shuffle by merging adjacent partitions on existing nodes, making it far faster when reducing partition count before writing to S3.")
    
    doc.save(os.path.join(OUTPUT_DIR, "Doc_2_AWS_Glue_PySpark_Masterclass.docx"))
    print("Generated Doc 2")

# =========================================================================
# DOC 3: Kafka Realtime Streaming & DynamoDB
# =========================================================================
def generate_doc3():
    doc = create_styled_document("Document 3: Real-Time Kafka Streaming & DynamoDB Fraud Engine", "Deloitte AWS Senior Data Engineer Interview Preparation Guide")
    
    add_heading_1(doc, "1. Real-Time Streaming Architecture")
    add_paragraph(doc, "The platform ingests real-time ATM swipe events via Kafka and serverless AWS Lambda:")
    add_bullet(doc, "Simulates high-velocity transactions emitting JSON messages with `txn_id`, `customer_id`, `amount`, `channel`, `latitude`, `longitude`, `timestamp`.", "Python Producer:")
    add_bullet(doc, "Processes real-time streams using velocity window calculations and Haversine distance math.", "Lambda Stream Processor:")
    add_bullet(doc, "If amount > $1000 or distance delta > 500km within 10 mins, flags transaction as anomaly.", "Fraud Detection Math:")

    add_heading_1(doc, "2. DynamoDB Operational Store Design")
    add_bullet(doc, "`fraud_alerts_db` created with Partition Key `alert_id` (STRING).", "Table Schema:")
    add_bullet(doc, "GSI `CustomerIndex` on `customer_id` (HASH) and `flagged_at` (RANGE) for instant sub-second lookup of customer fraud history.", "Global Secondary Index:")
    add_bullet(doc, "Pay-Per-Request (`PAY_PER_REQUEST`) billing mode ensuring $0 cost when idle.", "Capacity Mode:")

    add_heading_1(doc, "3. Streaming & NoSQL Interview Q&A")
    add_qa_block(doc, 1, "Why use DynamoDB instead of RDS/PostgreSQL for fraud alerts?", 
                 "DynamoDB provides single-digit millisecond latency at any scale, handles unpredictable traffic spikes seamlessly, and requires zero connection pooling overhead when invoked from thousands of serverless Lambda instances.")
    add_qa_block(doc, 2, "How do you guarantee exactly-once processing in your streaming pipeline?", 
                 "Idempotency keys: We use `txn_id` as a deduplication key in DynamoDB using conditional puts (`attribute_not_exists(alert_id)`), ensuring duplicate Kafka retries do not create duplicate alerts.")

    doc.save(os.path.join(OUTPUT_DIR, "Doc_3_Kafka_Realtime_Streaming_DynamoDB.docx"))
    print("Generated Doc 3")

# =========================================================================
# DOC 4: Step Functions Orchestration & Alerting
# =========================================================================
def generate_doc4():
    doc = create_styled_document("Document 4: AWS Step Functions Workflow Orchestration & Alerting", "Deloitte AWS Senior Data Engineer Interview Preparation Guide")
    
    add_heading_1(doc, "1. State Machine Workflow Design (ASL)")
    add_paragraph(doc, "Orchestrator state machine `enterprise-customer360-orchestrator-dev` execution steps:")
    add_bullet(doc, "Task `ValidateFileHeader` invokes Lambda `enterprise-customer360-file-validator-dev`.", "Step 1:")
    add_bullet(doc, "Task `BronzeIngestion` calls `glue:startJobRun.sync` passing `--S3_LANDING_PATH` using `States.Format()`.", "Step 2:")
    add_bullet(doc, "Task `SilverCleansing` calls `glue:startJobRun.sync` to transform Bronze to Silver.", "Step 3:")
    add_bullet(doc, "Task `EvaluateDataQuality` invokes `aws-sdk:glue:startDataQualityRulesetEvaluationRun`.", "Step 4:")
    add_bullet(doc, "Choice state `CheckDQResults` verifies `$.dqResult.RunId` presence.", "Step 5:")
    add_bullet(doc, "Task `GoldCustomer360` invokes Gold Iceberg aggregation job.", "Step 6:")
    add_bullet(doc, "On failure in any step, Catch block routes execution to `SendFailureAlert` Lambda publishing to SNS Topic.", "Step 7 Error Handling:")

    add_heading_1(doc, "2. Step Functions Interview Q&A")
    add_qa_block(doc, 1, "What is the difference between Standard and Express Step Functions?", 
                 "Standard Workflows are ideal for long-running ETL processes (up to 1 year) with exactly-once execution and step-by-step audit history. Express Workflows are designed for high-volume event processing (up to 5 mins) with at-least-once execution at lower cost.")
    add_qa_block(doc, 2, "How do you handle retries and error catching in Step Functions?", 
                 "We use `Retry` blocks with `ErrorEquals: ['Glue.ConcurrentRunsException']`, `IntervalSeconds: 30`, `BackoffRate: 2.0`, and `MaxAttempts: 3` alongside `Catch` blocks for `States.ALL` routing to notification Lambda.")

    doc.save(os.path.join(OUTPUT_DIR, "Doc_4_StepFunctions_Orchestration_Alerting.docx"))
    print("Generated Doc 4")

# =========================================================================
# DOC 5: S3 & Athena Lakehouse Data Lake
# =========================================================================
def generate_doc5():
    doc = create_styled_document("Document 5: S3 Medallion Lakehouse & Athena Analytics", "Deloitte AWS Senior Data Engineer Interview Preparation Guide")
    
    add_heading_1(doc, "1. S3 Lakehouse Bucket Structure & Security")
    add_paragraph(doc, "7-Bucket Medallion Lakehouse Topology:")
    add_bullet(doc, "Landing, Bronze, Silver, Gold, Quarantine, Scripts, Athena Results.", "Buckets:")
    add_bullet(doc, "All buckets enforce Server-Side Encryption (AES256) and Public Access Block (`block_public_acls = true`, `ignore_public_acls = true`).", "Security:")
    add_bullet(doc, "Landing bucket configured with lifecycle rule expiring raw files after 30 days.", "Lifecycle Rules:")

    add_heading_1(doc, "2. Amazon Athena Serverless Queries")
    add_paragraph(doc, "Glue Catalog table `dim_customers` and Gold `fact_customer_360` queried via Athena:")
    add_bullet(doc, "Partition pruning on `ingestion_date` reduces scanned bytes by up to 95%.", "Partition Pruning:")
    add_bullet(doc, "Apache Iceberg format in Gold enables ACID transactions, time-travel queries (`FOR SYSTEM_TIME AS OF`), and schema evolution.", "Apache Iceberg:")

    add_heading_1(doc, "3. S3 & Athena Interview Q&A")
    add_qa_block(doc, 1, "How do you prevent the 'Small File Problem' in S3 Data Lakes?", 
                 "In PySpark Glue jobs, we coalesce output DataFrames before writing to S3, target file sizes between 128MB - 512MB, and run periodic S3 compaction jobs.")
    add_qa_block(doc, 2, "How does Athena pricing work and how do you optimize query costs?", 
                 "Athena charges $5 per TB of data scanned. We optimize costs by using columnar Parquet/Iceberg formats, Snappy compression, partition pruning, and enforcing query result caching.")

    doc.save(os.path.join(OUTPUT_DIR, "Doc_5_S3_Athena_Lakehouse_DataLake.docx"))
    print("Generated Doc 5")

# =========================================================================
# DOC 6: AWS Lake Formation & Governance
# =========================================================================
def generate_doc6():
    doc = create_styled_document("Document 6: AWS Lake Formation Governance & Security", "Deloitte AWS Senior Data Engineer Interview Preparation Guide")
    
    add_heading_1(doc, "1. Governance & Access Control")
    add_bullet(doc, "IAM User `AdminUser` registered as Lake Formation Administrator.", "Data Lake Admin:")
    add_bullet(doc, "LF-Tag `Classification` created with values `Confidential`, `PII`, and `Public`.", "LF-Tag Taxonomy:")
    add_bullet(doc, "Tag-Based Access Control (TBAC) grants database & table permissions based on LF-Tags instead of managing individual IAM policies.", "TBAC Governance:")
    add_bullet(doc, "Registered `s3://enterprise-customer360-gold-dev-fz270l` in Lake Formation resource registry.", "Resource Registration:")

    add_heading_1(doc, "2. Security & IAM PassRole")
    add_qa_block(doc, 1, "What is the purpose of iam:PassRole in AWS Data Engineering?", 
                 "iam:PassRole allows a service (like Step Functions or Glue) to assume an IAM execution role to perform operations on your behalf. Without iam:PassRole permission on the caller policy, AWS blocks cross-service role passing.")
    add_qa_block(doc, 2, "How does Lake Formation differ from standard IAM policies?", 
                 "IAM policies provide coarse-grained access at the bucket or API level. Lake Formation provides fine-grained column-level and row-level security controls directly on Glue Catalog tables regardless of which query engine (Athena/Redshift) accesses the data.")

    doc.save(os.path.join(OUTPUT_DIR, "Doc_6_AWS_LakeFormation_Governance_Security.docx"))
    print("Generated Doc 6")

# =========================================================================
# DOC 7: IaC Terraform Infrastructure
# =========================================================================
def generate_doc7():
    doc = create_styled_document("Document 7: Infrastructure as Code (IaC) with Terraform", "Deloitte AWS Senior Data Engineer Interview Preparation Guide")
    
    add_heading_1(doc, "1. Terraform Module Architecture")
    add_paragraph(doc, "Modular Terraform IaC in `infra/terraform/`:")
    add_bullet(doc, "Configures S3 buckets, encryption, PAB, and lifecycle rules.", "s3.tf:")
    add_bullet(doc, "Defines Glue Catalog DB `customer360_db`, tables, jobs, and DQ rulesets.", "glue.tf:")
    add_bullet(doc, "Packages Python zip archives and creates Lambda functions with IAM roles.", "lambda.tf:")
    add_bullet(doc, "Creates state machine using `templatefile()` to inject ARNs dynamically.", "step_functions.tf:")
    add_bullet(doc, "Registers Lake Formation settings, permissions, and LF-Tags.", "lake_formation.tf:")

    add_heading_1(doc, "2. Terraform Best Practices & Interview Q&A")
    add_qa_block(doc, 1, "How do you manage Terraform state in a team environment?", 
                 "We store Terraform state in a centralized S3 backend with AES-256 encryption, use a DynamoDB table for state locking to prevent concurrent state updates, and maintain separate state files per environment (dev, staging, prod).")
    add_qa_block(doc, 2, "How do you handle secrets and sensitive variables in Terraform?", 
                 "We never hardcode secrets in `.tf` files. We use AWS Secrets Manager or Systems Manager Parameter Store and reference them via data sources, marking Terraform output variables as `sensitive = true`.")

    doc.save(os.path.join(OUTPUT_DIR, "Doc_7_IaC_Terraform_Infrastructure.docx"))
    print("Generated Doc 7")

# =========================================================================
# DOC 8: CI/CD GitHub Actions Pipeline
# =========================================================================
def generate_doc8():
    doc = create_styled_document("Document 8: CI/CD Deployment Pipeline via GitHub Actions", "Deloitte AWS Senior Data Engineer Interview Preparation Guide")
    
    add_heading_1(doc, "1. GitHub Actions Workflow Architecture (.github/workflows/deploy.yml)")
    add_bullet(doc, "Triggers automatically on code push to `main` branch or pull requests.", "Triggers:")
    add_bullet(doc, "Executes `flake8` linting, unittest discovery for 15 unit tests and 4 integration tests.", "Job 1 (Test):")
    add_bullet(doc, "Runs `terraform fmt -check` and `terraform validate` across IaC templates.", "Job 2 (Terraform Check):")
    add_bullet(doc, "Uses `aws s3 sync` to push updated PySpark scripts to script buckets upon successful build.", "Job 3 (Deploy):")

    add_heading_1(doc, "2. CI/CD Interview Q&A")
    add_qa_block(doc, 1, "How do you ensure zero-downtime deployments for PySpark Glue jobs?", 
                 "Glue script locations in S3 are versioned. CI/CD syncs the new script version to S3 while existing running Glue job instances complete safely. New job runs automatically pick up the updated script.")
    add_qa_block(doc, 2, "How do you pass AWS credentials securely in GitHub Actions?", 
                 "We use OpenID Connect (OIDC) to request short-lived AWS IAM role credentials dynamically, avoiding static `AWS_ACCESS_KEY_ID` storage in GitHub secrets wherever possible.")

    doc.save(os.path.join(OUTPUT_DIR, "Doc_8_CICD_GitHubActions_Pipeline.docx"))
    print("Generated Doc 8")

# =========================================================================
# DOC 9: PySpark & SparkSQL Deep-Dive Scenarios
# =========================================================================
def generate_doc9():
    doc = create_styled_document("Document 9: PySpark & Spark SQL Performance Tuning Scenarios", "Deloitte AWS Senior Data Engineer Interview Preparation Guide")
    
    add_heading_1(doc, "1. Memory Management & OOM Solutions")
    add_bullet(doc, "Increase executor memory or adjust `spark.memory.fraction` (default 0.6). Coalesce output partitions to avoid allocating memory for millions of small files.", "Out of Memory (OOM) Fix:")
    add_bullet(doc, "Occurs when data is unevenly distributed across keys. Solved by salting join keys (`concat(key, '_', random_int)`) or broadcasting smaller dimension tables.", "Data Skew Mitigation:")
    add_bullet(doc, "Use `broadcast(dim_df)` when joining small dimension tables (<100MB) with massive fact tables to bypass expensive shuffle stages.", "Broadcast Join:")

    add_heading_1(doc, "2. PySpark Interview Q&A")
    add_qa_block(doc, 1, "What is Spark DAG (Directed Acyclic Graph) and how does Spark optimize execution?", 
                 "Spark builds a DAG of transformations (narrow vs wide). Catalyst Optimizer performs logical optimization (constant folding, predicate pushdown, projection pruning) and generates optimized physical execution plans.")
    add_qa_block(doc, 2, "Explain Narrow vs Wide Transformations in Spark.", 
                 "Narrow transformations (e.g. map, filter, select) do not require data shuffling across worker nodes. Wide transformations (e.g. groupBy, join, distinct) require data shuffling across partitions over the network.")

    doc.save(os.path.join(OUTPUT_DIR, "Doc_9_PySpark_SparkSQL_DeepDive_Scenarios.docx"))
    print("Generated Doc 9")

# =========================================================================
# DOC 10: Deloitte Senior Consultant Mock Interview QnA
# =========================================================================
def generate_doc10():
    doc = create_styled_document("Document 10: Deloitte Senior AWS Data Engineer Mock Interview Q&A (25 Scenarios)", "Deloitte AWS Senior Data Engineer Interview Preparation Guide")
    
    add_heading_1(doc, "Top 25 Senior Data Engineer Scenario-Based Questions & Answers")
    
    questions = [
        ("Tell me about yourself and your background in AWS Data Engineering.",
         "I am a Senior AWS Data Engineer with over 6 years of experience designing scalable data lakehouses, streaming pipelines, and serverless ETL architectures. In my recent enterprise project, I architected a dual-path Customer 360 data platform using AWS Glue, Kafka, Step Functions, DynamoDB, and S3 Iceberg."),
        ("How do you handle schema evolution in your S3 Data Lake?",
         "We utilize Apache Iceberg format in our Gold layer which natively supports schema evolution (adding, renaming, or dropping columns) without requiring full historical table rewrites."),
        ("How do you ensure data quality across your ETL pipelines?",
         "We implement a multi-stage validation approach: Pre-ingestion schema checks via Lambda, Glue Data Quality DQDL rulesets evaluating completeness and uniqueness in Silver, and quarantine routing for corrupt records."),
        ("How do you monitor and alert on pipeline failures?",
         "Step Functions state machine catches step errors and routes to an alert Lambda that publishes detailed error tracebacks to Amazon SNS topic sending email/Slack notifications."),
        ("What is your approach to cost optimization on AWS?",
         "We leverage S3 Lifecycle rules to transition raw landing data to Glacier, use Glue G.1X auto-scaling DPUs, enforce Athena partition pruning, and use DynamoDB On-Demand capacity."),
        ("Explain how you handle deduplication in PySpark.",
         "We use Spark Window functions partitioning by primary key and ordering by updated_at timestamp descending, filtering for row_number == 1."),
        ("What is the difference between AWS Glue Crawlers and Glue Catalog Tables defined in Terraform?",
         "Glue Crawlers infer schemas dynamically by scanning data but can introduce unexpected schema changes. Defining catalog tables via IaC Terraform ensures strict schema enforcement and version control."),
        ("How do you handle late-arriving data in streaming pipelines?",
         "In our streaming pipeline, late-arriving events are processed into DynamoDB using event timestamp rather than processing timestamp, updating customer aggregations correctly."),
        ("Explain the role of IAM PassRole in Step Functions.",
         "PassRole allows Step Functions to pass the Glue IAM execution role to AWS Glue when launching job runs and Data Quality evaluation runs."),
        ("How do you secure PII data in S3 and Glue Catalog?",
         "We mask SSN and sensitive strings in Silver using PySpark functions, apply Lake Formation LF-Tags ('PII', 'Confidential') for column-level security, and enforce S3 SSE-KMS encryption.")
    ]
    
    for i, (q, a) in enumerate(questions, 1):
        add_qa_block(doc, i, q, a)
        
    doc.save(os.path.join(OUTPUT_DIR, "Doc_10_Deloitte_Senior_Consultant_Mock_Interview_QnA.docx"))
    print("Generated Doc 10")

if __name__ == "__main__":
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
        
    generate_doc1()
    generate_doc2()
    generate_doc3()
    generate_doc4()
    generate_doc5()
    generate_doc6()
    generate_doc7()
    generate_doc8()
    generate_doc9()
    generate_doc10()
    print("\nSUCCESS: All 10 Word documents generated in D:\\Deloitte_Mock_Interview\\!")
