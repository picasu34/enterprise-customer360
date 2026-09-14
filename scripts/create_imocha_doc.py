"""
Generate Document 13: Deloitte iMocha 40-Minute AWS Senior Consultant Exam Master Guide
Saved in D:\\Deloitte_Mock_Interview\\Doc_13_Deloitte_iMocha_40min_Exam_Mastery.docx
"""
import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

OUTPUT_FILE = r"D:\Deloitte_Mock_Interview\Doc_13_Deloitte_iMocha_40min_Exam_Mastery.docx"

doc = docx.Document()
for section in doc.sections:
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)

# Title
p_title = doc.add_paragraph()
r_title = p_title.add_run("Deloitte iMocha 40-Minute AWS Senior Consultant Assessment Master Guide")
r_title.font.name = 'Arial'
r_title.font.size = Pt(20)
r_title.font.bold = True
r_title.font.color.rgb = RGBColor(0, 51, 102)

p_sub = doc.add_paragraph()
r_sub = p_sub.add_run("Complete Exam Format Breakdown, Core Topic Weights, & High-Probability iMocha Test Questions with Answers")
r_sub.font.name = 'Arial'
r_sub.font.size = Pt(11.5)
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
    r.font.size = Pt(12)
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

# Section 1: Email Assessment Summary
add_heading_1("1. Deloitte iMocha Assessment Overview")
add_bullet("AWS Senior Consultant", "Assessment Name:")
add_bullet("iMocha (Webcam & Screen Proctored Test)", "Testing Platform:")
add_bullet("40 Minutes", "Exam Duration:")
add_bullet("25 - 30 Multiple Choice / Multi-Select / Code Snippet Questions (~1.2 - 1.5 mins per question).", "Question Count & Speed:")
add_bullet("Webcam monitoring, full-screen lock, tab-switch detection, copy-paste disabled.", "Proctoring Guidelines:")

# Section 2: Core Exam Topic Breakdown
add_heading_1("2. Core Topic Breakdown & Weightage")
add_bullet("PySpark DataFrame transformations, Window functions, catalyst optimizer, RDD operations, Spark memory tuning.", "PySpark & Distributed Processing (30%):")
add_bullet("Glue 4.0 runtime, DynamicFrames, DPUs, Glue Data Catalog, Glue Data Quality (DQDL), Glue Crawlers.", "AWS Glue & Data Quality (25%):")
add_bullet("Redshift DistKeys (EVEN, KEY, ALL), SortKeys (COMPOUND, INTERLEAVED), Redshift Spectrum, Athena engine v3, Presto SQL, partition pruning.", "Amazon Redshift & Athena (20%):")
add_bullet("Step Functions (Standard vs Express), ASL JSON, Retry/Catch backoff, Lambda cold starts, RDS Proxy connection pooling.", "AWS Lambda & Step Functions (15%):")
add_bullet("S3 Security, SSE-KMS encryption, Lake Formation LF-Tags (TBAC), Terraform state locking, iam:PassRole permissions.", "AWS Governance, Security & IaC (10%):")

# Section 3: High-Probability iMocha Test Questions
add_heading_1("3. High-Probability iMocha Test Questions & Explanations")

add_qa(1, "Which PySpark method reduces partition counts without triggering a full network data shuffle?",
       "coalesce(N). Unlike repartition(N) which performs a full shuffle across all nodes, coalesce(N) merges adjacent partitions on existing nodes, making it ideal for reducing file counts before writing to S3.")

add_qa(2, "In AWS Glue, what is the default DPU capacity allocated for a standard G.1X worker type?",
       "1 DPU = 4 vCPUs and 16 GB memory per G.1X worker.")

add_qa(3, "What occurs when an AWS Step Functions state machine calls glue:startDataQualityRulesetEvaluationRun without iam:PassRole permission?",
       "AWS returns an AccessDeniedException because Step Functions is attempting to pass the Glue execution IAM role to the Glue service without authorization.")

add_qa(4, "Which Amazon Redshift distribution style replicates a complete small dimension table across all compute nodes?",
       "DISTSTYLE ALL. Replicating small dimension tables across all compute nodes eliminates network shuffles during joins with large fact tables.")

add_qa(5, "In PySpark, what is the difference between ROW_NUMBER(), RANK(), and DENSE_RANK()?",
       "ROW_NUMBER() assigns consecutive unique integers (1, 2, 3). RANK() leaves gaps after duplicate tied values (1, 2, 2, 4). DENSE_RANK() assigns consecutive numbers without gaps after ties (1, 2, 2, 3).")

add_qa(6, "How does Amazon Athena pricing calculate cost for executing a SQL query?",
       "Athena charges $5.00 per TB of data scanned from S3. Using columnar formats (Parquet/ORC) and partition pruning reduces scanned data size, directly lowering query cost.")

add_qa(7, "Which Lake Formation feature enables access control based on organizational taxonomy rather than granular IAM policies?",
       "Tag-Based Access Control (TBAC) using LF-Tags (e.g. Classification=PII or Department=Finance).")

add_qa(8, "How do you resolve Lambda connection pool exhaustion when querying Amazon RDS during high concurrency spikes?",
       "Implement Amazon RDS Proxy between Lambda and RDS to pool and share database connections across concurrent serverless Lambda invocations.")

add_qa(9, "Which AWS Glue parameter parameter combines multiple small files in S3 into optimal splits before feeding Spark tasks?",
       "groupFiles: 'inPartition' or setting 'groupSize'.")

add_qa(10, "What is the primary advantage of Apache Iceberg tables over raw S3 Parquet files?",
       "Apache Iceberg provides ACID transactions, snapshot isolation, schema evolution, and row-level DELETE/UPDATE operations without requiring full historical table rewrites.")

doc.save(OUTPUT_FILE)
print("Successfully generated Doc 13!")
