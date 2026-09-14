# ===================================================================================
# AWS Lake Formation: Data Governance & Fine-Grained Security (PII Masking)
# ===================================================================================

resource "aws_lakeformation_data_lake_settings" "settings" {
  admins = [
    data.aws_caller_identity.current.arn,
    aws_iam_role.glue_exec_role.arn
  ]
}

# Register Gold S3 bucket location in Lake Formation
resource "aws_lakeformation_resource" "gold_location" {
  arn = aws_s3_bucket.buckets["gold"].arn
}

# Tag-Based Access Control Tag definition
resource "aws_lakeformation_lf_tag" "pii_tag" {
  depends_on = [aws_lakeformation_data_lake_settings.settings]

  key    = "Classification"
  values = ["Public", "Confidential", "PII"]
}

# Grant database access to Glue role
resource "aws_lakeformation_permissions" "glue_db_permissions" {
  principal   = aws_iam_role.glue_exec_role.arn
  permissions = ["ALL", "ALTER", "CREATE_TABLE", "DROP"]

  database {
    name = aws_glue_catalog_database.customer360_db.name
  }
}

# Attach LF-Tag 'Classification = Public' to Database customer360_db
resource "aws_lakeformation_resource_lf_tags" "db_public_tag" {
  depends_on = [aws_lakeformation_lf_tag.pii_tag]

  database {
    name = aws_glue_catalog_database.customer360_db.name
  }

  lf_tag {
    key   = aws_lakeformation_lf_tag.pii_tag.key
    value = "Public"
  }
}

# Attach LF-Tag 'Classification = PII' to Sensitive Columns in dim_customers
resource "aws_lakeformation_resource_lf_tags" "dim_customers_pii_columns" {
  depends_on = [aws_lakeformation_lf_tag.pii_tag, aws_glue_catalog_table.dim_customers]

  table_with_columns {
    database_name = aws_glue_catalog_database.customer360_db.name
    name          = aws_glue_catalog_table.dim_customers.name
    column_names  = ["customer_id"]
  }

  lf_tag {
    key   = aws_lakeformation_lf_tag.pii_tag.key
    value = "PII"
  }
}
