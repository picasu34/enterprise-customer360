"""
Generate Document 16: Reddit, TeamBlind & Taro Community Deloitte AWS Interview Questions
Saved in D:\\Deloitte_Mock_Interview\\Doc_16_Reddit_Blind_Community_Questions.docx
"""
import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

OUTPUT_FILE = r"D:\Deloitte_Mock_Interview\Doc_16_Reddit_Blind_Community_Questions.docx"

doc = docx.Document()
for section in doc.sections:
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)

# Title
p_title = doc.add_paragraph()
r_title = p_title.add_run("Reddit, TeamBlind & Taro Community Deloitte AWS Questions")
r_title.font.name = 'Arial'
r_title.font.size = Pt(20)
r_title.font.bold = True
r_title.font.color.rgb = RGBColor(0, 51, 102)

p_sub = doc.add_paragraph()
r_sub = p_sub.add_run("Verified Interview Questions & Architectural Trade-off Scenarios Reported on Reddit (r/dataengineering), TeamBlind, & Taro")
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

# Section 1: Community Insights Summary
add_heading_1("1. Community Insights (Reddit, Blind & Taro)")
add_bullet("Designing pipeline re-run safety (idempotency), handling mid-stream job crashes without duplicate writes, horizontal vs vertical scaling.", "Key iMocha & L1 Themes:")
add_bullet("Emphasizing architectural trade-offs (e.g. why Glue over EMR, why Redshift over DynamoDB for analytics), cost-performance optimization, and client communication.", "Senior Consultant Expectations:")
add_bullet("STAR method responses quantifying operational results (e.g. 50% cost reduction, 80% reduction in query latency).", "Behavioral & Delivery:")

# Section 2: Reported Questions & Answers
add_heading_1("2. Verified Community Questions & Detailed Answers")

add_qa(1, "What is Pipeline Idempotency and how do you design idempotent Glue ETL jobs?",
       "An idempotent pipeline produces the exact same state regardless of how many times it is executed with the same input. In AWS Glue PySpark, we achieve idempotency by writing data using partition overwrites (mode('overwrite')) or executing MERGE INTO / UPSERT operations on Apache Iceberg tables rather than raw appends.")

add_qa(2, "When should you use Horizontal Scaling (Scale Out) vs Vertical Scaling (Scale Up) in AWS Data Processing?",
       "Vertical Scaling (increasing vCPU/RAM per node, e.g., upgrading from Glue G.1X to G.2X) is preferred for memory-heavy single-node tasks like large in-memory model training. Horizontal Scaling (adding more worker DPUs/nodes) is preferred for distributed PySpark transformations handling large dataset volumes.")

add_qa(3, "How do you handle late-arriving stream data in AWS Lambda and DynamoDB?",
       "We store event timestamps alongside ingestion timestamps. When an event arrives out of order, Lambda updates the customer aggregation record in DynamoDB using conditional expressions based on event timestamp rather than processing timestamp.")

add_qa(4, "How do you justify Redshift vs DynamoDB for a financial client?",
       "DynamoDB is a NoSQL key-value database optimized for sub-second single-row lookups (e.g. real-time fraud alert status). Redshift is a columnar data warehouse optimized for complex OLAP SQL analytics across millions of historical rows.")

add_qa(5, "What happens when an S3 bucket policy and an IAM user policy conflict?",
       "In AWS security evaluation, an explicit DENY in any policy (bucket policy, IAM policy, or SCP) always overrides any ALLOW. If there is no explicit DENY, an explicit ALLOW in either policy grants access.")

add_qa(6, "How do you prevent PySpark Broadcast Hash Join OOM crashes?",
       "If the small table exceeds driver/executor memory during broadcast (default limit spark.sql.autoBroadcastJoinThreshold is 10MB), Spark crashes. We either disable broadcast join (set threshold to -1) or force Sort-Merge Join.")

add_qa(7, "What is the purpose of AWS KMS Multi-Region Keys in cross-region S3 data lakes?",
       "KMS Multi-Region Keys share the same key ID and key material across regions, allowing encrypted S3 data replicated to a secondary region to be decrypted seamlessly without re-encrypting with a different regional key.")

add_qa(8, "How do you handle schema drift when a source database adds new columns in an incremental CDC load?",
       "We use AWS Glue Schema Registry or Apache Iceberg format in Gold. Iceberg supports schema evolution (adding columns on-the-fly) without breaking existing Athena queries or historical Parquet files.")

add_qa(9, "What is a Glue DynamicFrame bookmark and how does it prevent re-processing S3 data?",
       "Glue Job Bookmarks maintain state across runs by tracking processed S3 file keys and timestamps, ensuring subsequent Glue executions only process new or modified S3 objects.")

add_qa(10, "How do you structure your answer to 'Describe a complex technical disagreement with a client or team member'?",
       "Use the STAR method: State the situation (e.g. client wanted to store raw logs in Redshift, creating high cost), explain your task, describe your action (conducted a POC comparing S3 + Athena vs Redshift cost/performance), and share the result (saved client 60% on storage costs while maintaining sub-second query speeds).")

doc.save(OUTPUT_FILE)
print("Successfully generated Doc 16!")
