# ===================================================================================
# AWS Glue Catalog, PySpark Jobs, & Data Quality Definitions
# ===================================================================================

resource "aws_glue_catalog_database" "customer360_db" {
  name        = "customer360_db"
  description = "Central Metadata Catalog for Medallion Customer 360 Architecture"
}

resource "aws_iam_role" "glue_exec_role" {
  name = "${var.project_name}-glue-role-${var.environment}"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Action    = "sts:AssumeRole"
      Effect    = "Allow"
      Principal = { Service = "glue.amazonaws.com" }
    }]
  })
}

resource "aws_iam_role_policy_attachment" "glue_service" {
  role       = aws_iam_role.glue_exec_role.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSGlueServiceRole"
}

resource "aws_iam_role_policy" "glue_s3_policy" {
  name = "${var.project_name}-glue-s3-policy"
  role = aws_iam_role.glue_exec_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect   = "Allow"
        Action   = ["s3:GetObject", "s3:PutObject", "s3:DeleteObject", "s3:ListBucket"]
        Resource = "*"
      }
    ]
  })
}

# Glue Job 1: Bronze Ingest
resource "aws_glue_job" "bronze_ingest" {
  name              = "${var.project_name}-bronze-ingest-${var.environment}"
  role_arn          = aws_iam_role.glue_exec_role.arn
  glue_version      = "4.0"
  worker_type       = "G.1X"
  number_of_workers = var.glue_dpu_capacity

  command {
    name            = "glueetl"
    script_location = "s3://${aws_s3_bucket.buckets["scripts"].id}/scripts/bronze_ingest.py"
    python_version  = "3"
  }

  default_arguments = {
    "--job-language"                     = "python"
    "--enable-metrics"                   = "true"
    "--enable-continuous-cloudwatch-log" = "true"
    "--enable-auto-scaling"              = "true"
  }
}

# Glue Job 2: Silver Cleanse
resource "aws_glue_job" "silver_cleanse" {
  name              = "${var.project_name}-silver-cleanse-${var.environment}"
  role_arn          = aws_iam_role.glue_exec_role.arn
  glue_version      = "4.0"
  worker_type       = "G.1X"
  number_of_workers = var.glue_dpu_capacity

  command {
    name            = "glueetl"
    script_location = "s3://${aws_s3_bucket.buckets["scripts"].id}/scripts/silver_cleanse.py"
    python_version  = "3"
  }

  default_arguments = {
    "--job-language"                     = "python"
    "--enable-metrics"                   = "true"
    "--enable-continuous-cloudwatch-log" = "true"
    "--enable-auto-scaling"              = "true"
  }
}

# Glue Job 3: Gold Customer 360 (Iceberg)
resource "aws_glue_job" "gold_customer360" {
  name              = "${var.project_name}-gold-customer360-${var.environment}"
  role_arn          = aws_iam_role.glue_exec_role.arn
  glue_version      = "4.0"
  worker_type       = "G.1X"
  number_of_workers = var.glue_dpu_capacity

  command {
    name            = "glueetl"
    script_location = "s3://${aws_s3_bucket.buckets["scripts"].id}/scripts/gold_customer360.py"
    python_version  = "3"
  }

  default_arguments = {
    "--job-language"                     = "python"
    "--enable-metrics"                   = "true"
    "--enable-continuous-cloudwatch-log" = "true"
    "--enable-auto-scaling"              = "true"
    "--datalake-formats"                 = "iceberg"
  }
}

# Catalog Table for Silver dim_customers
resource "aws_glue_catalog_table" "dim_customers" {
  name          = "dim_customers"
  database_name = aws_glue_catalog_database.customer360_db.name
  table_type    = "EXTERNAL_TABLE"

  storage_descriptor {
    location      = "s3://${aws_s3_bucket.buckets["silver"].id}/dim_customers/"
    input_format  = "org.apache.hadoop.hive.ql.io.parquet.MapredParquetInputFormat"
    output_format = "org.apache.hadoop.hive.ql.io.parquet.MapredParquetOutputFormat"

    ser_de_info {
      name                  = "ParquetSerDe"
      serialization_library = "org.apache.hadoop.hive.ql.io.parquet.serde.ParquetHiveSerDe"
    }

    columns {
      name = "customer_id"
      type = "string"
    }
  }
}

# AWS Glue Data Quality Ruleset
resource "aws_glue_data_quality_ruleset" "banking_dq" {
  depends_on  = [aws_glue_catalog_table.dim_customers]
  name        = "BankingDataQualityRuleset"
  description = "AWS Glue Data Quality rules for Banking Silver datasets"

  ruleset = <<EOF
Rules = [
    Completeness "customer_id" > 0.95,
    IsUnique "customer_id",
    ColumnDataType "customer_id" = "STRING"
]
EOF

  target_table {
    database_name = aws_glue_catalog_database.customer360_db.name
    table_name    = aws_glue_catalog_table.dim_customers.name
  }
}
