"""
Generate Document 15: LeetCode, GeeksforGeeks & InterviewQuery Deloitte AWS iMocha Patterns
Saved in D:\\Deloitte_Mock_Interview\\Doc_15_LeetCode_GeeksForGeeks_iMocha_Patterns.docx
"""
import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

OUTPUT_FILE = r"D:\Deloitte_Mock_Interview\Doc_15_LeetCode_GeeksForGeeks_iMocha_Patterns.docx"

doc = docx.Document()
for section in doc.sections:
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)

# Title
p_title = doc.add_paragraph()
r_title = p_title.add_run("LeetCode & GeeksforGeeks Deloitte AWS iMocha Question Patterns")
r_title.font.name = 'Arial'
r_title.font.size = Pt(20)
r_title.font.bold = True
r_title.font.color.rgb = RGBColor(0, 51, 102)

p_sub = doc.add_paragraph()
r_sub = p_sub.add_run("Compiled Technical Question Patterns & PySpark/SQL Code Logic from LeetCode, GeeksforGeeks & InterviewQuery")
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

# Section 1: LeetCode & GFG Patterns Summary
add_heading_1("1. Core LeetCode & GeeksforGeeks iMocha Question Patterns")
add_bullet("Window functions (ROW_NUMBER, DENSE_RANK, LEAD, LAG), CTEs, self-joins, left_anti joins, aggregate filtering.", "Advanced SQL Patterns:")
add_bullet("PySpark Window specification, map vs flatMap, coalesce vs repartition, cache/persist memory management, UDF vs native functions.", "PySpark API Patterns:")
add_bullet("SCD Type 1 (overwrite attributes) vs SCD Type 2 (historical valid_from / valid_to flagging), data lineage, idempotent pipeline retries.", "Data Modeling & Architecture:")

# Section 2: Code & Conceptual Questions
add_heading_1("2. High-Frequency Technical Questions & Solutions")

add_qa(1, "How do LEAD() and LAG() window functions differ in SQL?",
       "LAG(col, offset) accesses data from a previous row in the partition, useful for calculating transaction time deltas. LEAD(col, offset) accesses data from a subsequent row.")

add_qa(2, "What is the difference between map() and flatMap() in Spark RDD/DataFrame operations?",
       "map() returns a 1-to-1 transformation (one element output per element input). flatMap() returns a 1-to-N transformation (0 or more output elements flattened into a single sequence per input element).")

add_qa(3, "What is a Left Anti Join (left_anti) in PySpark and SQL?",
       "A Left Anti Join returns rows from the left DataFrame/table that have NO matching key in the right DataFrame/table, commonly used for identifying missing records or orphan keys.")

add_qa(4, "Explain SCD Type 1 vs SCD Type 2 in Data Warehousing.",
       "SCD Type 1 overwrites old record values with new values, keeping no historical record. SCD Type 2 creates a new row with updated values, maintaining history using surrogate keys, effective_date, end_date, and current_flag columns.")

add_qa(5, "What is the difference between PySpark cache() and persist()?",
       "cache() is a shorthand for persist(StorageLevel.MEMORY_AND_DISK). persist() allows specifying custom storage levels such as MEMORY_ONLY, MEMORY_ONLY_SER, or DISK_ONLY.")

add_qa(6, "Why are native PySpark SQL functions preferred over custom Python UDFs?",
       "Native PySpark functions run directly inside the optimized JVM executor process. Custom Python UDFs require serializing data out of JVM into a Python worker process and back, causing massive CPU and memory serialization overhead.")

add_qa(7, "Given a table of transaction records, how do you find the top 3 highest spending transactions per customer?",
       "Use ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY amount DESC) in a CTE, and filter WHERE row_num <= 3.")

add_qa(8, "How do you handle schema evolution when adding a new column to a PySpark DataFrame writing to S3 Parquet?",
       "Standard Parquet fails on missing columns. Set .option('mergeSchema', 'true') during Spark read, or use Apache Iceberg tables in Gold which natively support schema evolution.")

add_qa(9, "What happens when you call unpersist() on a cached PySpark DataFrame?",
       "unpersist() explicitly removes the DataFrame's cached partitions from executor storage memory, freeing up RAM for subsequent transformation tasks.")

add_qa(10, "In a distributed Spark join, how does Spark handle a join between a 50GB Fact table and a 10MB Dimension table?",
       "Spark automatically triggers a Broadcast Hash Join. The driver broadcasts the 10MB DataFrame to all worker nodes, eliminating the need to shuffle the 50GB Fact table over the network.")

doc.save(OUTPUT_FILE)
print("Successfully generated Doc 15!")
