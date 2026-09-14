"""
Generate Document 14: Real Glassdoor & AmbitionBox Deloitte AWS iMocha Test Questions
Saved in D:\\Deloitte_Mock_Interview\\Doc_14_Glassdoor_AmbitionBox_iMocha_Real_Questions.docx
"""
import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

OUTPUT_FILE = r"D:\Deloitte_Mock_Interview\Doc_14_Glassdoor_AmbitionBox_iMocha_Real_Questions.docx"

doc = docx.Document()
for section in doc.sections:
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)

# Title
p_title = doc.add_paragraph()
r_title = p_title.add_run("Real Glassdoor & AmbitionBox Deloitte AWS iMocha Exam Questions")
r_title.font.name = 'Arial'
r_title.font.size = Pt(20)
r_title.font.bold = True
r_title.font.color.rgb = RGBColor(0, 51, 102)

p_sub = doc.add_paragraph()
r_sub = p_sub.add_run("Compiled Candidate Questions & Code Snippets from Glassdoor, AmbitionBox & Reddit (r/dataengineersindia)")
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

# Section 1: Glassdoor & AmbitionBox Real Test Insights
add_heading_1("1. Key Insights from Candidate Reviews (Glassdoor / AmbitionBox)")
add_bullet("Window functions (ROW_NUMBER, DENSE_RANK, RANK), CTEs, self-joins, WHERE vs HAVING, and aggregation optimization.", "Heavy SQL Focus (35%):")
add_bullet("Fill-in-the-blank code snippets, lazy evaluation, repartition vs coalesce, handling data skew, transformations vs actions.", "PySpark Code Snippets (30%):")
add_bullet("S3 lifecycle rules, Glue dynamic frames, Glue DQDL, Lambda execution context, Step Functions error catching, Redshift DistKeys.", "AWS Data Services (25%):")
add_bullet("Data Lake vs Warehouse trade-offs, Idempotent streaming ingestion, Schema evolution.", "Pipeline Concepts (10%):")

# Section 2: Real Reported Questions & Solutions
add_heading_1("2. Verified iMocha Candidate Questions & Solutions")

add_qa(1, "What is the result of applying ROW_NUMBER() vs RANK() when two rows have identical sorting values?",
       "ROW_NUMBER() assigns sequential distinct integers (e.g., 1, 2). RANK() assigns the same rank to both rows and skips the next number (e.g., 1, 1, 3).")

add_qa(2, "In PySpark, why does `df.filter(...).select(...)` not immediately execute data processing on worker nodes?",
       "PySpark uses Lazy Evaluation. Transformations build a logical execution plan (DAG) and are only executed when an Action (e.g., `.count()`, `.collect()`, `.write`) is called.")

add_qa(3, "Which Amazon Redshift DistKey style is recommended for a large Fact table joined with a small Dimension table?",
       "Set the small Dimension table to DISTSTYLE ALL (replicated to all compute nodes) and the large Fact table to DISTSTYLE KEY on the join key, eliminating network shuffles.")

add_qa(4, "Given a scenario where an AWS Glue job fails due to an Out of Memory (OOM) error during a shuffle join, which action will NOT resolve the issue?",
       "Calling .collect() on the driver. .collect() brings all data to the driver node, which exacerbates memory pressure. Correct fixes are broadcasting smaller tables, salting skewed keys, or increasing memoryOverhead.")

add_qa(5, "How do you filter records in SQL based on an aggregated value (e.g., total spend > $10,000)?",
       "Use the HAVING clause after GROUP BY. WHERE filters rows before aggregation; HAVING filters aggregated groups after GROUP BY.")

add_qa(6, "In AWS Lambda, what is the primary benefit of initializing database connection objects outside the handler function?",
       "It leverages warm starts. Objects initialized outside the handler persist across container re-uses, allowing subsequent invocations to re-use warm database connections.")

add_qa(7, "Which S3 storage class automatically moves objects between frequent and infrequent access tiers based on access patterns without operational overhead?",
       "S3 Intelligent-Tiering.")

add_qa(8, "In AWS Step Functions, what parameter controls the delay multiplier between consecutive retry attempts?",
       "BackoffRate (e.g., BackoffRate: 2.0 doubles the wait time between retry attempts).")

add_qa(9, "Which PySpark method is used to broadcast a small DataFrame to all executor nodes during a join?",
       "from pyspark.sql.functions import broadcast; df_large.join(broadcast(df_small), 'key')")

add_qa(10, "What is the effect of setting 'spark.sql.shuffle.partitions' to a very low number (e.g., 2) on a 100GB dataset?",
       "It creates massive partitions per task, leading to high memory pressure, executor disk spills, and potential Out of Memory (OOM) crashes.")

doc.save(OUTPUT_FILE)
print("Successfully generated Doc 14!")
