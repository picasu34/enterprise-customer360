# ===================================================================================
# S3 Medallion Lakehouse Storage Buckets
# ===================================================================================

locals {
  bucket_names = {
    landing    = "${var.project_name}-landing-${var.environment}-${random_string.suffix.result}"
    bronze     = "${var.project_name}-bronze-${var.environment}-${random_string.suffix.result}"
    silver     = "${var.project_name}-silver-${var.environment}-${random_string.suffix.result}"
    gold       = "${var.project_name}-gold-${var.environment}-${random_string.suffix.result}"
    quarantine = "${var.project_name}-quarantine-${var.environment}-${random_string.suffix.result}"
    athena     = "${var.project_name}-athena-results-${var.environment}-${random_string.suffix.result}"
    scripts    = "${var.project_name}-scripts-${var.environment}-${random_string.suffix.result}" # Added Scripts Bucket
  }
}

resource "aws_s3_bucket" "buckets" {
  for_each      = local.bucket_names
  bucket        = each.value
  force_destroy = true
}

resource "aws_s3_bucket_server_side_encryption_configuration" "sse" {
  for_each = aws_s3_bucket.buckets

  bucket = each.value.id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

resource "aws_s3_bucket_public_access_block" "pab" {
  for_each = aws_s3_bucket.buckets

  bucket                  = each.value.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# Enable S3 EventBridge notifications on landing bucket
resource "aws_s3_bucket_notification" "landing_eventbridge" {
  bucket      = aws_s3_bucket.buckets["landing"].id
  eventbridge = true
}

# Lifecycle rule to transition raw landing objects to Glacier after 30 days
resource "aws_s3_bucket_lifecycle_configuration" "landing_lifecycle" {
  bucket = aws_s3_bucket.buckets["landing"].id

  rule {
    id     = "archive-landing-data"
    status = "Enabled"

    filter {}

    transition {
      days          = 30
      storage_class = "GLACIER"
    }
  }
}