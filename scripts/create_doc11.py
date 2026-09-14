"""
Generate Document 11: Deloitte Bonus Crack-The-Interview Q&A Guide
Adds 15 advanced scenario-based questions specifically for Deloitte Senior Consultant technical rounds.
Saves to D:\\Deloitte_Mock_Interview\\Doc_11_Deloitte_Bonus_Crack_The_Interview_QnA.docx
"""
import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

OUTPUT_FILE = r"D:\Deloitte_Mock_Interview\Doc_11_Deloitte_Bonus_Crack_The_Interview_QnA.docx"

doc = docx.Document()
for section in doc.sections:
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)

# Title
p_title = doc.add_paragraph()
r_title = p_title.add_run("Document 11: Deloitte Bonus 'Crack-The-Interview' Master Guide")
r_title.font.name = 'Arial'
r_title.font.size = Pt(20)
r_title.font.bold = True
r_title.font.color.rgb = RGBColor(0, 51, 102)

p_sub = doc.add_paragraph()
r_sub = p_sub.add_run("15 Advanced Technical & Architectural Scenario Q&As for Senior Consultant Rounds")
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

def add_qa(q_num, question, answer):
    p_q = doc.add_paragraph()
    p_q.paragraph_format.space_before = Pt(12)
    p_q.paragraph_format.space_after = Pt(4)
    r_q = p_q.add_run(f"Q{q_num}: {question}")
    r_q.font.name = 'Arial'
    r_q.font.size = Pt(11.5)
    r_q.font.bold = True
    r_q.font.color.rgb = RGBColor(180, 40, 40)
    
    p_a = doc.add_paragraph()
    p_a.paragraph_format.space_after = Pt(8)
    r_a = p_a.add_run(f"Answer: {answer}")
    r_a.font.name = 'Arial'
    r_a.font.size = Pt(10.5)
    r_a.font.color.rgb = RGBColor(30, 30, 30)

add_heading_1("Category 1: Advanced PySpark Production Troubleshooting")

add_qa(1, "What causes 'Container killed by YARN/Kubernetes for exceeding memory limits' in AWS Glue/EMR?",
       "This occurs when overhead memory (JVM overhead, Python process memory, or non-heap allocation) exceeds `spark.executor.memoryOverhead` (default 10% of executor memory). Fix: Increase `spark.executor.memoryOverhead` to 20%, switch from Python UDFs to native Vectorized PySpark/Pandas UDFs (Arrow), or reduce partition data size.")

add_qa(2, "How do you diagnose and fix PySpark 'Spill (Memory)' vs 'Spill (Disk)' in Spark UI?",
       "Spill occurs when partition data exceeds the allocated execution memory during shuffle/sort. Spark spills data to local disk, causing massive I/O slowdowns. Solution: Increase partition count (`repartition()`), tune `spark.sql.shuffle.partitions` (default 200), or allocate executors with larger RAM per core (e.g. G.2X worker types in Glue).")

add_qa(3, "How do you handle Small File Problem in S3 when reading millions of 1KB JSON files?",
       "Direct S3 reads of millions of small files cause HTTP GET throttling and massive Spark driver overhead. Solution: Use AWS Glue `groupFiles: inPartition` or `groupSize` parameters to combine small S3 objects into larger splits before feeding Spark workers, or run S3 compaction jobs using Apache Iceberg `optimize` / `rewrite_data_files`.")

add_heading_1("Category 2: Data Lake Governance, Iceberg & GDPR Compliance")

add_qa(4, "How do you implement GDPR / CCPA 'Right to be Forgotten' (Data Deletion) on S3 Parquet Data Lakes?",
       "Standard Parquet on S3 requires rewriting entire partition files to delete a single row. We solve this by using Apache Iceberg tables in Gold. Iceberg supports row-level `DELETE FROM gold_db.fact_customer_360 WHERE customer_id = 'CUST_123'` using positional delete files (merge-on-read) without rewriting the entire dataset.")

add_qa(5, "How do you prevent Data Drift and Schema Breaking Changes when source systems add/modify columns?",
       "We enforce schema contracts. In Landing, Lambda pre-validates strict schemas. In Silver/Gold, we use Glue Data Catalog schema validation with schema evolution enabled on Apache Iceberg, preventing unexpected data type mutations from breaking downstream queries.")

add_qa(6, "What is Lake Formation Cell-Level Security and how does it work?",
       "Lake Formation Cell-Level Security allows filtering both columns AND rows based on caller permissions. For example, a financial analyst can query `fact_customer_360` but will only see non-PII columns for customers within their assigned region.")

add_heading_1("Category 3: Disaster Recovery, Resilience & High Availability")

add_qa(7, "How do you design Cross-Region Disaster Recovery (DR) for an S3 Lakehouse & DynamoDB?",
       "For S3: Enable S3 Cross-Region Replication (CRR) from primary region (us-east-1) to secondary region (us-west-2) with KMS key alias matching. For DynamoDB: Enable DynamoDB Global Tables for multi-region active-active replication with sub-second replication latency.")

add_qa(8, "How do you handle Step Functions execution timeouts or Glue job hangs?",
       "In Step Functions ASL, we specify `TimeoutSeconds: 3600` on Task states to prevent stuck jobs from running indefinitely. In Glue jobs, we configure `--user-defined-execution-timeout` (e.g. 60 mins) and set up CloudWatch alarms for Glue job state changes.")

add_qa(9, "How do you manage database connections when Lambda functions query Relational Databases (RDS)?",
       "Invoking thousands of Lambda instances directly against RDS causes connection exhaustion. Solution: Use AWS RDS Proxy which pools and shares relational database connections, keeping active connections stable under serverless concurrency spikes.")

add_heading_1("Category 4: Senior Consultant (SC) Client Delivery & Leadership")

add_qa(10, "How do you justify choosing AWS Glue over AWS EMR to a client CTO?",
       "AWS Glue is serverless, requiring zero cluster management, auto-scales DPUs on demand, and incurs $0 cost when idle—ideal for event-driven or scheduled batch workloads. AWS EMR is preferred when running custom open-source frameworks (Flink, Presto, HBase), requiring persistent clusters running 24/7 with fine-grained HDFS/EC2 tuning.")

add_qa(11, "How do you handle a scenario where business requirements change mid-sprint?",
       "As a Senior Consultant, I apply agile change control. I assess the impact on architectural scope, timeline, and cost, discuss trade-offs with product owners, update IaC Terraform modules modularly, and log technical debt if temporary compromises are needed.")

add_qa(12, "How do you control and reduce AWS cloud spend for a large enterprise data platform?",
       "1) Implement S3 Intelligent-Tiering / Glacier lifecycle rules. 2) Right-size Glue worker DPUs using Auto-Scaling. 3) Enforce Athena partition pruning and columnar formats. 4) Use DynamoDB On-Demand for unpredictable workloads. 5) Set AWS Budgets with CloudWatch SNS alerts.")

add_qa(13, "What is a Data Mesh architecture and how does your project align with it?",
       "Data Mesh decentralizes data ownership into domain-oriented data products (e.g. Customer Domain, Transactions Domain). In our project, each layer (Bronze, Silver, Gold) acts as a governed data product with clear ownership, Lake Formation governance, and Athena SQL consumption endpoints.")

add_qa(14, "How do you test PySpark jobs locally before deploying to AWS Glue?",
       "We decouple Spark logic into pure transformation functions (`def cleanse_crm_customers(spark, df)`). We run unit tests locally using local PySpark (`pytest` / `unittest`) with synthetic DataFrames without needing a live AWS connection, saving time and cloud costs.")

add_qa(15, "Why Deloitte? (How to answer for Deloitte specifically)",
       "Deloitte leads enterprise digital transformation with a strong focus on cloud data engineering, AI, and business value. I bring deep hands-on expertise in AWS serverless lakehouses, PySpark optimization, and IaC, and I thrive in Deloitte's collaborative, client-focused environment solving complex data challenges.")

doc.save(OUTPUT_FILE)
print("Successfully generated Doc 11!")
