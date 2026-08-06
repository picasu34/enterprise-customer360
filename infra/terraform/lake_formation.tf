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
