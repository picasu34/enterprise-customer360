"""
Generate Document 17: YouTube & LinkedIn Social Media Deloitte AWS Interview Questions
Saved in D:\\Deloitte_Mock_Interview\\Doc_17_YouTube_LinkedIn_Social_Media_Questions.docx
"""
import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

OUTPUT_FILE = r"D:\Deloitte_Mock_Interview\Doc_17_YouTube_LinkedIn_Social_Media_Questions.docx"

doc = docx.Document()
for section in doc.sections:
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)

# Title
p_title = doc.add_paragraph()
r_title = p_title.add_run("YouTube & LinkedIn Social Media Deloitte AWS Questions")
r_title.font.name = 'Arial'
r_title.font.size = Pt(20)
r_title.font.bold = True
r_title.font.color.rgb = RGBColor(0, 51, 102)

p_sub = doc.add_paragraph()
r_sub = p_sub.add_run("Real Candidate Experiences & Interview Patterns Compiled from YouTube Tech Channels & LinkedIn Posts")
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

# Section 1: Social Media Insights Summary
add_heading_1("1. Key Social Media Trends (YouTube & LinkedIn)")
add_bullet("iMocha tests evaluate production-readiness, error recovery, and SQL/PySpark code execution logic under 40 minutes.", "iMocha Screening Focus:")
add_bullet("How do you handle a pipeline crash halfway through? How do you optimize S3 storage costs? How do you prevent data corruption?", "Scenario-Based Questions:")
add_bullet("Demonstrating end-to-end delivery ownership, architectural trade-offs, and communication using the STAR framework.", "Senior Consultant Ownership:")

# Section 2: Reported Questions & Answers
add_heading_1("2. Verified Questions & Answers from YouTube & LinkedIn Candidates")

add_qa(1, "What do you do if a 10-step Glue batch pipeline crashes at Step 4?",
       "We design the pipeline using AWS Step Functions with job bookmarks or state checkpointing. When re-triggered, Step Functions evaluates the failed execution state and resumes processing from Step 4 instead of executing Step 1-3 again, saving execution time and compute costs.")

add_qa(2, "What is the difference between PySpark `df1.subtract(df2)` and `df1.join(df2, 'id', 'left_anti')`?",
       "`df1.subtract(df2)` performs a row-level set difference requiring both DataFrames to have identical schemas. `df1.join(df2, 'id', 'left_anti')` filters rows in `df1` based on key matching in `df2`, regardless of whether other columns match.")

add_qa(3, "When should you choose S3 Intelligent-Tiering over Glacier Deep Archive?",
       "Use **S3 Intelligent-Tiering** for data with unknown, changing, or unpredictable access patterns (e.g. active analytics tables) where instant access is required without retrieval fees. Use **Glacier Deep Archive** for long-term compliance archives accessed 1-2 times per year with acceptable 12-hour retrieval times.")

add_qa(4, "How do you eliminate AWS Lambda Cold Start latency for high-concurrency APIs?",
       "Use **Provisioned Concurrency**, which pre-warms a specified number of execution environments. Additionally, minimize deployment package size, keep initialization logic outside the handler function, and avoid unnecessary heavy imports.")

add_qa(5, "What is the difference between S3 Bucket Policies and IAM Policies?",
       "IAM Policies are attached to IAM users/roles defining what actions they can take across AWS services. S3 Bucket Policies are resource-based policies attached directly to an S3 bucket controlling who (across accounts) can access that specific bucket.")

add_qa(6, "How do you optimize a slow PySpark join when one DataFrame has 10 million rows and the other has 1,000 rows?",
       "Use a **Broadcast Hash Join**. Wrap the 1,000-row DataFrame with `broadcast(df_small)`. Spark sends the small DataFrame to all executor nodes, avoiding an expensive network shuffle of the 10-million-row DataFrame.")

add_qa(7, "What is the difference between a Data Lake, Data Warehouse, and Data Lakehouse?",
       "A **Data Lake** (S3) stores structured/unstructured raw data cheaply. A **Data Warehouse** (Redshift) stores structured schema-on-write data optimized for SQL OLAP. A **Data Lakehouse** combines both using open formats (Apache Iceberg/Delta Lake) bringing ACID transactions and SQL performance directly to S3.")

add_qa(8, "How do you secure PII data in S3 and Athena?",
       "Mask or hash PII values (SSN, credit cards) in the PySpark Silver layer, enforce SSE-KMS encryption on S3, and restrict column/row access using AWS Lake Formation Tag-Based Access Control (TBAC).")

add_qa(9, "What is the role of DynamoDB Global Secondary Indexes (GSI)?",
       "A GSI allows querying DynamoDB items using an alternate partition key (and optional sort key) without scanning the entire table, enabling sub-second lookups on non-primary key attributes.")

add_qa(10, "How do you explain a technical project to non-technical client stakeholders?",
       "Focus on business outcomes (e.g. 'We built an automated system that flags fraudulent ATM transactions in under 1 second, saving $2M annually') rather than low-level technical jargon, using simple visual flow diagrams.")

doc.save(OUTPUT_FILE)
print("Successfully generated Doc 17!")
