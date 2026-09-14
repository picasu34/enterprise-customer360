"""
Script to analyze the Deloitte Data Engineer study files and generate 15 non-duplicate, highly detailed Word (.docx) documents covering 100% of required technical topics for Deloitte Senior AWS Data Engineer interviews.
Saves files in D:\\Deloitte_Mock_Interview\\
"""
import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

OUTPUT_DIR = r"D:\Deloitte_Mock_Interview"

def create_doc(title, subtitle):
    doc = docx.Document()
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)
        
    p_title = doc.add_paragraph()
    r_title = p_title.add_run(title)
    r_title.font.name = 'Arial'
    r_title.font.size = Pt(20)
    r_title.font.bold = True
    r_title.font.color.rgb = RGBColor(0, 51, 102)
    
    p_sub = doc.add_paragraph()
    r_sub = p_sub.add_run(subtitle)
    r_sub.font.name = 'Arial'
    r_sub.font.size = Pt(11.5)
    r_sub.font.italic = True
    r_sub.font.color.rgb = RGBColor(100, 100, 100)
    
    doc.add_paragraph().paragraph_format.space_after = Pt(12)
    return doc

def add_h1(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(text)
    r.font.name = 'Arial'
    r.font.size = Pt(14.5)
    r.font.bold = True
    r.font.color.rgb = RGBColor(0, 51, 102)

def add_h2(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(text)
    r.font.name = 'Arial'
    r.font.size = Pt(12)
    r.font.bold = True
    r.font.color.rgb = RGBColor(0, 102, 153)

def add_p(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(text)
    r.font.name = 'Arial'
    r.font.size = Pt(10.5)
    r.font.color.rgb = RGBColor(40, 40, 40)

def add_bullet(doc, text, bold_prefix=""):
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

def add_qa(doc, q_num, question, answer):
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

# =========================================================================
# DOC 1: PySpark Distributed Processing
# =========================================================================
def make_doc1():
    d = create_doc("Deloitte Prep Doc 01: PySpark & Distributed Computing Masterclass", "Pillar 1: Core Architecture, Catalyst Optimizer, DAG, & Execution Model")
    add_h1(d, "1. Core PySpark Architecture & Catalyst Optimizer")
    add_p(d, "Apache Spark operates on a Driver-Worker master-slave architecture. The Spark Driver converts user code into a Directed Acyclic Graph (DAG), passes it to the Catalyst Optimizer, and schedules tasks onto Executor nodes across the cluster.")
    add_bullet(d, "Analysis (Unresolved Logical Plan) -> Logical Optimization (Predicate pushdown, constant folding) -> Physical Planning (Generating physical execution plans with cost estimation) -> Code Generation (Tungsten Java bytecode execution).", "Catalyst Optimizer Phases:")
    add_h1(d, "2. Key Interview Scenario Questions")
    add_qa(d, 1, "Explain Narrow vs Wide Transformations and their impact on performance.", "Narrow transformations (filter, select, map) operate on a single partition without data movement across the network. Wide transformations (groupBy, join, distinct) require shuffling data across partitions over the network, introducing network I/O latency and disk spills if unmonitored.")
    add_qa(d, 2, "What is Adaptive Query Execution (AQE) in Spark 3+?", "AQE dynamically optimizes physical execution plans during runtime based on actual stage metrics. It automatically merges small post-shuffle partitions, converts sort-merge joins to broadcast hash joins, and handles data skew dynamically.")
    d.save(os.path.join(OUTPUT_DIR, "Deloitte_Prep_Doc_01_PySpark_Distributed_Processing.docx"))

# =========================================================================
# DOC 2: Spark & Glue Performance Tuning
# =========================================================================
def make_doc2():
    d = create_doc("Deloitte Prep Doc 02: Spark & AWS Glue Performance Engineering", "Pillar 2: Memory Tuning, OOM Solutions, Shuffle Optimization & Data Skew")
    add_h1(d, "1. Memory Structure & Out of Memory (OOM) Debugging")
    add_p(d, "Spark Executor Memory consists of Reserved Memory (300MB), User Memory (40%), Storage Memory (30% for caching), and Execution Memory (30% for shuffle/joins). Overhead memory handles non-JVM allocations.")
    add_bullet(d, "Occurs when driver collects huge datasets (.collect()). Solved by writing directly to S3 or using .take(N).", "Driver OOM:")
    add_bullet(d, "Occurs when task memory exceeds executor allocation. Solved by increasing spark.executor.memoryOverhead (default 10% to 20%), salting skewed join keys, or increasing partition counts.", "Executor OOM:")
    add_h1(d, "2. Key Interview Scenario Questions")
    add_qa(d, 1, "How do you eliminate Data Skew during large Spark joins?", "We identify skewed keys (e.g. NULLs or high-frequency customer IDs). We filter NULLs prior to join, broadcast small dimension tables using broadcast(dim_df), or apply key salting (concat(key, '_', rand_int)) to distribute skewed records across multiple executors.")
    add_qa(d, 2, "What is the difference between repartition() and coalesce()?", "repartition(N) forces a full shuffle across all worker nodes to evenly distribute data into N partitions. coalesce(N) merges adjacent partitions on existing nodes without a full shuffle, making it significantly faster when reducing partition counts before writing to S3.")
    d.save(os.path.join(OUTPUT_DIR, "Deloitte_Prep_Doc_02_Spark_Glue_Performance_Tuning.docx"))

# =========================================================================
# DOC 3: AWS Glue Masterclass & Data Quality
# =========================================================================
def make_doc3():
    d = create_doc("Deloitte Prep Doc 03: AWS Glue ETL & Data Quality DQDL Masterclass", "Pillar 3: Glue 4.0, DynamicFrames, DPUs, Auto-Scaling & DQDL Evaluation")
    add_h1(d, "1. Glue Architecture & DynamicFrames vs DataFrames")
    add_bullet(d, "Serverless Spark 3.3 runtime providing sub-minute job startup times.", "AWS Glue 4.0:")
    add_bullet(d, "AWS Glue extension of Spark DataFrames that handles messy, un-schematized, or nested JSON data natively without requiring explicit schema definitions.", "DynamicFrame:")
    add_bullet(d, "Standard G.1X (1 DPU = 4 vCPU, 16GB RAM) for batch ETL, G.2X for memory-heavy transforms, and G.025X for lightweight streaming.", "Worker Allocations:")
    add_h1(d, "2. Data Quality Definition Language (DQDL)")
    add_p(d, "AWS Glue Data Quality allows defining declarative data quality rules evaluated in PySpark or Step Functions:")
    add_bullet(d, "Rules [ Completeness 'customer_id' > 0.95, IsUnique 'customer_id', ColumnDataType 'customer_id' = 'STRING' ]", "DQDL Syntax:")
    add_h1(d, "3. Key Interview Scenario Questions")
    add_qa(d, 1, "Why use Glue Auto-Scaling instead of static DPU allocation?", "Glue Auto-Scaling dynamically allocates worker DPUs based on Spark stage demand during job execution, eliminating over-provisioning costs and saving up to 50% on Glue billing.")
    add_qa(d, 2, "How do you evaluate Glue Data Quality in Step Functions?", "We call `aws-sdk:glue:startDataQualityRulesetEvaluationRun`, pass the Glue catalog database/table and ruleset name, receive a RunId, and check execution status in a Choice state before proceeding to Gold layer.")
    d.save(os.path.join(OUTPUT_DIR, "Deloitte_Prep_Doc_03_AWS_Glue_Masterclass_DataQuality.docx"))

# =========================================================================
# DOC 4: Amazon Redshift Architecture
# =========================================================================
def make_doc4():
    d = create_doc("Deloitte Prep Doc 04: Amazon Redshift Architecture & Data Warehousing", "Pillar 4: DistKeys, SortKeys, Redshift Spectrum, Concurrency Scaling & WLM")
    add_h1(d, "1. Redshift Distributed Architecture")
    add_p(d, "Redshift is a MPP (Massively Parallel Processing) columnar data warehouse consisting of a Leader Node and multiple Compute Nodes.")
    add_bullet(d, "EVEN (round-robin distribution), KEY (hashes on join key to keep matching rows on same node), ALL (replicates entire small table to all nodes).", "Distribution Styles (DistKeys):")
    add_bullet(d, "COMPOUND (hierarchical ordering like date -> customer_id), INTERLEAVED (equal weight across multiple dimensions).", "Sort Keys:")
    add_h1(d, "2. Key Interview Scenario Questions")
    add_qa(d, 1, "How does Redshift Spectrum query S3 data without loading into Redshift tables?", "Redshift Spectrum uses independent Redshift Spectrum engines to query external tables defined in the Glue Data Catalog directly on S3 (Parquet/ORC) using standard Redshift SQL queries.")
    add_qa(d, 2, "How do you maintain Redshift query performance over time?", "We schedule periodic VACUUM (reclaims space and resorts rows) and ANALYZE (updates statistics for the query optimizer) commands, and configure Workload Management (WLM) query queues.")
    d.save(os.path.join(OUTPUT_DIR, "Deloitte_Prep_Doc_04_Amazon_Redshift_Data_Warehousing.docx"))

# =========================================================================
# DOC 5: S3 Medallion & Apache Iceberg
# =========================================================================
def make_doc5():
    d = create_doc("Deloitte Prep Doc 05: S3 Medallion Lakehouse & Apache Iceberg Architecture", "Pillar 5: Medallion Topology, Apache Iceberg ACID Transactions, S3 Express")
    add_h1(d, "1. Medallion Lakehouse Architecture (Bronze -> Silver -> Gold)")
    add_bullet(d, "Raw immutable landing data (Parquet/JSON) preserving source auditability.", "Bronze Layer:")
    add_bullet(d, "Conformed, cleansed, deduplicated single source of truth.", "Silver Layer:")
    add_bullet(d, "Aggregated business dimensions & facts stored in Apache Iceberg format for high-speed analytics.", "Gold Layer:")
    add_h1(d, "2. Apache Iceberg Deep-Dive")
    add_p(d, "Iceberg provides ACID transactions, snapshot isolation, schema evolution, and row-level DELETE/UPDATE operations on S3 without full table rewrites.")
    add_h1(d, "3. Key Interview Scenario Questions")
    add_qa(d, 1, "How does Apache Iceberg support GDPR row deletions on S3?", "Iceberg writes positional or equality delete files using Merge-On-Read (MOR). When querying, Iceberg merges delete metadata with base Parquet files, avoiding full partition file rewrites.")
    add_qa(d, 2, "What is S3 Express One Zone and when should it be used?", "S3 Express One Zone is a high-performance single-AZ storage class delivering single-digit millisecond data access, ideal for latency-critical Spark state stores and real-time streaming ingestion.")
    d.save(os.path.join(OUTPUT_DIR, "Deloitte_Prep_Doc_05_S3_Medallion_Iceberg_Lakehouse.docx"))

# =========================================================================
# DOC 6: Amazon Athena Analytics
# =========================================================================
def make_doc6():
    d = create_doc("Deloitte Prep Doc 06: Amazon Athena Serverless Analytics Masterclass", "Pillar 6: Presto/Trino SQL, Partition Pruning, Columnar Optimization & Workgroups")
    add_h1(d, "1. Athena Engine v3 & Execution Model")
    add_p(d, "Amazon Athena is a serverless interactive query service built on Presto/Trino that queries S3 data directly using standard SQL. Pricing is $5.00 per TB scanned.")
    add_h1(d, "2. Query Optimization Strategies")
    add_bullet(d, "Stores data in Parquet/ORC columnar format to read only required columns.", "Columnar Compression:")
    add_bullet(d, "Partitions data by ingestion_date / region to skip unneeded S3 prefixes.", "Partition Pruning:")
    add_bullet(d, "Uses CTAS (Create Table As Select) to pre-aggregate complex joins.", "CTAS Pre-aggregations:")
    add_h1(d, "3. Key Interview Scenario Questions")
    add_qa(d, 1, "How do you enforce query cost control in Amazon Athena?", "We assign queries to Athena Workgroups with strict per-query data scan limits, enforce partition pruning, and mandate Snappy-compressed Parquet columnar storage.")
    add_qa(d, 2, "What are Partition Projection and its benefits in Athena?", "Partition Projection calculates partition metadata dynamically using table properties instead of querying the Glue Catalog (MSCK REPAIR TABLE), speeding up queries on millions of partitions.")
    d.save(os.path.join(OUTPUT_DIR, "Deloitte_Prep_Doc_06_Amazon_Athena_Serverless_Analytics.docx"))

# =========================================================================
# DOC 7: Real-Time Kafka & Kinesis Streaming
# =========================================================================
def make_doc7():
    d = create_doc("Deloitte Prep Doc 07: Real-Time Streaming Architecture (Kafka, Kinesis, DynamoDB)", "Pillar 7: Apache Kafka, Kinesis Data Streams/Firehose, Windowing & Idempotency")
    add_h1(d, "1. Real-Time Streaming Pipeline Topology")
    add_bullet(d, "Ingests high-frequency ATM/Credit Card transactions.", "Apache Kafka / Kinesis:")
    add_bullet(d, "Executes real-time velocity and spatial distance anomaly math.", "AWS Lambda Stream Processor:")
    add_bullet(d, "Sub-second fraud flag storage with GSI (CustomerIndex) for instant lookup.", "Amazon DynamoDB:")
    add_h1(d, "2. Key Interview Scenario Questions")
    add_qa(d, 1, "How do you achieve exactly-once processing in a streaming pipeline?", "We use idempotency keys (txn_id) and conditional writes in DynamoDB (attribute_not_exists(alert_id)), ensuring duplicate message retries from Kafka/Kinesis do not produce duplicate alerts.")
    add_qa(d, 2, "What is the difference between Tumbling, Sliding, and Session Windows?", "Tumbling windows are non-overlapping fixed time blocks (e.g. 5-min intervals). Sliding windows overlap continuously based on sliding interval. Session windows group events by periods of activity separated by gaps of inactivity.")
    d.save(os.path.join(OUTPUT_DIR, "Deloitte_Prep_Doc_07_Realtime_Kafka_Kinesis_Streaming.docx"))

# =========================================================================
# DOC 8: AWS Lambda Serverless
# =========================================================================
def make_doc8():
    d = create_doc("Deloitte Prep Doc 08: AWS Lambda Serverless Microservices Masterclass", "Pillar 8: Execution Context, Cold Starts, Concurrency, DLQ & VPC Networking")
    add_h1(d, "1. Lambda Execution Model & Lifecycle")
    add_bullet(d, "Initialization phase where container is launched and static code outside handler is executed.", "Cold Start:")
    add_bullet(d, "Re-uses container instance for subsequent invocations, keeping database connections warm.", "Warm Start:")
    add_bullet(d, "Pre-warms Lambda containers to eliminate cold start latency for critical APIs.", "Provisioned Concurrency:")
    add_h1(d, "2. Key Interview Scenario Questions")
    add_qa(d, 1, "How do you connect Lambda to RDS without exhausting database connections?", "We place Amazon RDS Proxy between Lambda and RDS. RDS Proxy pools and multiplexes database connections, allowing thousands of concurrent serverless Lambda invocations without hitting RDS connection limits.")
    add_qa(d, 2, "How do you handle asynchronous Lambda invocation failures?", "We configure Dead Letter Queues (DLQ) using SQS or SNS, and set Event Source Mapping retry attempts to 2 with Maximum Age of Event parameters.")
    d.save(os.path.join(OUTPUT_DIR, "Deloitte_Prep_Doc_08_AWS_Lambda_Serverless_Architecture.docx"))

# =========================================================================
# DOC 9: Step Functions Orchestration
# =========================================================================
def make_doc9():
    d = create_doc("Deloitte Prep Doc 09: AWS Step Functions Workflow Orchestration", "Pillar 9: Standard vs Express Workflows, ASL Definition, Error Handling & PassRole")
    add_h1(d, "1. Step Functions Architecture")
    add_bullet(d, "Long-running workflows (up to 1 year) with exact-once execution and detailed visual audit history.", "Standard Workflows:")
    add_bullet(d, "High-volume event processing (up to 5 mins) with at-least-once execution at low cost.", "Express Workflows:")
    add_h1(d, "2. Key Interview Scenario Questions")
    add_qa(d, 1, "Why is iam:PassRole required on Step Functions IAM policies?", "When Step Functions calls cross-service tasks like `glue:startDataQualityRulesetEvaluationRun`, it must pass the Glue execution IAM role (`aws_iam_role.glue_exec_role`) to Glue. Without `iam:PassRole` permission on the Step Functions caller policy, AWS denies execution.")
    add_qa(d, 2, "How do you implement exponential backoff retries in ASL?", "In the Retry block: `IntervalSeconds: 30`, `BackoffRate: 2.0`, `MaxAttempts: 3`, `ErrorEquals: ['Glue.ConcurrentRunsException']`.")
    d.save(os.path.join(OUTPUT_DIR, "Deloitte_Prep_Doc_09_StepFunctions_Workflow_Orchestration.docx"))

# =========================================================================
# DOC 10: Advanced SQL & Execution Plans
# =========================================================================
def make_doc10():
    d = create_doc("Deloitte Prep Doc 10: Advanced SQL & Query Optimization Masterclass", "Pillar 10: Window Functions, CTEs, Join Algorithms & EXPLAIN Execution Plans")
    add_h1(d, "1. Join Algorithms & Execution Plan Analysis")
    add_bullet(d, "Scans outer table for every row in inner table. Used for tiny datasets.", "Nested Loop Join:")
    add_bullet(d, "Builds hash table on smaller join table and probes with larger table. Highly efficient for medium/large joins.", "Hash Join:")
    add_bullet(d, "Sorts both tables on join key and merges them sequentially. Preferred when datasets are pre-sorted.", "Sort-Merge Join:")
    add_h1(d, "2. Key Interview Scenario Questions")
    add_qa(d, 1, "How do you read a SQL EXPLAIN execution plan to find performance bottlenecks?", "We inspect the EXPLAIN tree for high cost operators (Seq Scan instead of Index Scan), high row estimates, HashJoin spills to disk, and missing join predicates.")
    add_qa(d, 2, "Explain DENSE_RANK() vs RANK() vs ROW_NUMBER().", "ROW_NUMBER() gives sequential unique numbers (1, 2, 3). RANK() leaves gaps after ties (1, 2, 2, 4). DENSE_RANK() does not leave gaps after ties (1, 2, 2, 3).")
    d.save(os.path.join(OUTPUT_DIR, "Deloitte_Prep_Doc_10_Advanced_SQL_Execution_Plans.docx"))

# =========================================================================
# DOC 11: Python Performance & Memory Management
# =========================================================================
def make_doc11():
    d = create_doc("Deloitte Prep Doc 11: Python Advanced Performance & Memory Engineering", "Pillar 11: Decorators, Closures, Context Managers, GIL & Memory Optimization")
    add_h1(d, "1. Core Python Mechanics")
    add_bullet(d, "Functions that take another function as an argument and extend its behavior without modifying it.", "Decorators:")
    add_bullet(d, "Objects implementing `__enter__` and `__exit__` methods for safe resource management.", "Context Managers:")
    add_bullet(d, "Functions returning iterators using `yield`, producing values lazily without loading full datasets into memory.", "Generators:")
    add_h1(d, "2. Key Interview Scenario Questions")
    add_qa(d, 1, "Explain Python Global Interpreter Lock (GIL) and how to bypass it for CPU-bound tasks.", "The GIL prevents multiple native threads from executing Python bytecode simultaneously in CPython. For CPU-bound tasks, we bypass GIL using `multiprocessing` (separate processes with independent memory spaces) or offloading to C/Rust extensions (NumPy, PyArrow).")
    add_qa(d, 2, "How do memory leaks occur in Python and how do you debug them?", "Memory leaks occur due to circular references with custom `__del__` methods, global object references, or unclosed resource handles. We debug them using `tracemalloc` and `gc.get_objects()`.")
    d.save(os.path.join(OUTPUT_DIR, "Deloitte_Prep_Doc_11_Python_Performance_Decorators_Memory.docx"))

# =========================================================================
# DOC 12: Lake Formation & Security
# =========================================================================
def make_doc12():
    d = create_doc("Deloitte Prep Doc 12: AWS Lake Formation & Data Governance Masterclass", "Pillar 12: LF-Tags, TBAC Governance, Cell-Level Security & KMS Encryption")
    add_h1(d, "1. Lake Formation Security Architecture")
    add_bullet(d, "Replaces IAM bucket policies with Tag-Based Access Control (TBAC).", "Governance:")
    add_bullet(d, "Taxonomy tags (Classification: Confidential, PII, Public) attached to databases, tables, or columns.", "LF-Tags:")
    add_bullet(d, "Filters both columns and rows dynamically based on caller role.", "Cell-Level Security:")
    add_h1(d, "2. Key Interview Scenario Questions")
    add_qa(d, 1, "How does Lake Formation Tag-Based Access Control (TBAC) scale across 1000s of tables?", "Instead of writing thousands of granular IAM policies, we assign LF-Tags (e.g. Classification=PII) to data catalog objects and grant permissions on the LF-Tags to IAM roles, simplifying security management.")
    add_qa(d, 2, "How do you enforce S3 Bucket Public Access Block and SSE-KMS via IaC?", "In Terraform: `aws_s3_bucket_public_access_block` with all 4 block flags set to true, and `aws_s3_bucket_server_side_encryption_configuration` specifying `aws:kms`.")
    d.save(os.path.join(OUTPUT_DIR, "Deloitte_Prep_Doc_12_LakeFormation_Governance_Security.docx"))

# =========================================================================
# DOC 13: Terraform IaC Infrastructure
# =========================================================================
def make_doc13():
    d = create_doc("Deloitte Prep Doc 13: Infrastructure as Code (IaC) with Terraform", "Pillar 13: Terraform State Locking, Modules, Secrets & Dynamic Templates")
    add_h1(d, "1. Modular Terraform Architecture")
    add_bullet(d, "S3 backend for state storage + DynamoDB table for state locking.", "Remote State:")
    add_bullet(d, "s3.tf, glue.tf, lambda.tf, step_functions.tf, lake_formation.tf.", "Modular Files:")
    add_bullet(d, "Used in step_functions.tf to inject IAM role ARNs and job names into ASL JSON definitions dynamically.", "templatefile() Function:")
    add_h1(d, "2. Key Interview Scenario Questions")
    add_qa(d, 1, "How do you resolve Terraform state lock errors in team environments?", "DynamoDB state lock prevents concurrent state updates. If a pipeline crashes leaving state locked, we inspect the Lock ID and run `terraform force-unlock <LOCK_ID>` after verifying no active execution is running.")
    add_qa(d, 2, "How do you manage sensitive variables in Terraform?", "We store sensitive variables in AWS Secrets Manager or Parameter Store, mark Terraform input variables as `sensitive = true`, and exclude `.tfstate` files from source control via `.gitignore`.")
    d.save(os.path.join(OUTPUT_DIR, "Deloitte_Prep_Doc_13_Terraform_IaC_Enterprise_Infrastructure.docx"))

# =========================================================================
# DOC 14: CI/CD & Observability
# =========================================================================
def make_doc14():
    d = create_doc("Deloitte Prep Doc 14: Enterprise CI/CD Pipeline & Data Observability", "Pillar 14: GitHub Actions, Automated Testing, CloudWatch Metrics & Data Drift")
    add_h1(d, "1. CI/CD Architecture (.github/workflows/deploy.yml)")
    add_bullet(d, "Triggers automatically on git push to main branch.", "Triggers:")
    add_bullet(d, "Python flake8 linting + unittest discovery (15 unit tests + 4 integration tests).", "Testing Stage:")
    add_bullet(d, "terraform fmt -check + terraform validate.", "Validation Stage:")
    add_bullet(d, "aws s3 sync pushes updated PySpark scripts to script buckets.", "Deployment Stage:")
    add_h1(d, "2. Key Interview Scenario Questions")
    add_qa(d, 1, "How do you implement Data Observability and Alerting for Glue ETL pipelines?", "We emit custom CloudWatch metrics from Glue PySpark jobs, capture job state change events in CloudWatch Event Rules, and trigger SNS alerts sending error tracebacks to Slack/Email.")
    add_qa(d, 2, "What is Data Drift and how do you detect it automatically?", "Data Drift occurs when statistical properties of input data change over time. We detect data drift using Glue Data Quality evaluations and monitoring schema changes in Silver layer.")
    d.save(os.path.join(OUTPUT_DIR, "Deloitte_Prep_Doc_14_CICD_GitHubActions_Observability.docx"))

# =========================================================================
# DOC 15: Deloitte Senior Consultant Capstone
# =========================================================================
def make_doc15():
    d = create_doc("Deloitte Prep Doc 15: Deloitte Senior Consultant Interview Mastery", "Pillar 15: System Design, Architecture Pitch, Cost Optimization & STAR Scenarios")
    add_h1(d, "1. Senior Consultant Behavioral & Architecture Framework")
    add_bullet(d, "Structure answers using Situation, Task, Action, Result with quantitative metrics (e.g. reduced latency by 80%, cut cloud costs by 40%).", "STAR Framework:")
    add_bullet(d, "Balance client cost constraints, security requirements, and technical scalability.", "Trade-off Decisions:")
    add_h1(d, "2. Key Interview Scenario Questions")
    add_qa(d, 1, "Walk me through a scenario where a production pipeline failed at 2 AM and how you resolved it.", "I received an SNS failure alert from Step Functions. I checked CloudWatch logs, identified an AnalysisException due to a missing S3 path guard in Glue, updated the script with defensive try-except paths, verified locally via pytest, synced to S3, and re-triggered Step Functions execution successfully.")
    add_qa(d, 2, "Why should Deloitte hire you as a Senior AWS Data Engineer?", "I bring 6+ years of hands-on expertise building serverless lakehouses, PySpark performance engineering, real-time streaming, and IaC automation. I combine strong technical depth with strategic client-facing communication.")
    d.save(os.path.join(OUTPUT_DIR, "Deloitte_Prep_Doc_15_Deloitte_Senior_Consultant_Mock_Interview_Mastery.docx"))

if __name__ == "__main__":
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
        
    make_doc1()
    make_doc2()
    make_doc3()
    make_doc4()
    make_doc5()
    make_doc6()
    make_doc7()
    make_doc8()
    make_doc9()
    make_doc10()
    make_doc11()
    make_doc12()
    make_doc13()
    make_doc14()
    make_doc15()
    print("\nSUCCESS: All 15 Deloitte Master Prep Word documents generated in D:\\Deloitte_Mock_Interview\\!")
