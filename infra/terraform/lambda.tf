# ===================================================================================
# Lambda Functions & Event Trigger Mapping
# ===================================================================================

# SNS Topic for failure alerts
resource "aws_sns_topic" "alerts_topic" {
  name = "${var.project_name}-alerts-${var.environment}"
}

resource "aws_sns_topic_subscription" "alert_email" {
  topic_arn = aws_sns_topic.alerts_topic.arn
  protocol  = "email"
  endpoint  = var.alert_email
}

# IAM Role for Lambda Functions
resource "aws_iam_role" "lambda_exec_role" {
  name = "${var.project_name}-lambda-exec-role-${var.environment}"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Action    = "sts:AssumeRole"
      Effect    = "Allow"
      Principal = { Service = "lambda.amazonaws.com" }
    }]
  })
}

resource "aws_iam_role_policy" "lambda_policy" {
  name = "${var.project_name}-lambda-policy"
  role = aws_iam_role.lambda_exec_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "logs:CreateLogGroup",
          "logs:CreateLogStream",
          "logs:PutLogEvents"
        ]
        Resource = "arn:aws:logs:*:*:*"
      },
      {
        Effect   = "Allow"
        Action   = ["s3:GetObject", "s3:PutObject", "s3:CopyObject", "s3:ListBucket"]
        Resource = "*"
      },
      {
        Effect   = "Allow"
        Action   = ["dynamodb:PutItem", "dynamodb:GetItem", "dynamodb:Query"]
        Resource = aws_dynamodb_table.fraud_alerts.arn
      },
      {
        Effect   = "Allow"
        Action   = ["sns:Publish"]
        Resource = aws_sns_topic.alerts_topic.arn
      }
    ]
  })
}

# Archive packages for Lambda source code
data "archive_file" "file_validator_zip" {
  type        = "zip"
  source_file = "${path.module}/../../lambda/validator/file_validator.py"
  output_path = "${path.module}/file_validator.zip"
}

data "archive_file" "stream_processor_zip" {
  type        = "zip"
  source_file = "${path.module}/../../lambda/stream_processor/kafka_stream_processor.py"
  output_path = "${path.module}/kafka_stream_processor.zip"
}

data "archive_file" "sns_alert_zip" {
  type        = "zip"
  source_file = "${path.module}/../../lambda/notifier/sns_alert.py"
  output_path = "${path.module}/sns_alert.zip"
}

# Lambda 1: File Validator
resource "aws_lambda_function" "file_validator" {
  filename         = data.archive_file.file_validator_zip.output_path
  source_code_hash = data.archive_file.file_validator_zip.output_base64sha256
  function_name    = "${var.project_name}-file-validator-${var.environment}"
  role             = aws_iam_role.lambda_exec_role.arn
  handler          = "file_validator.lambda_handler"
  runtime          = "python3.12"
  timeout          = 60

  environment {
    variables = {
      QUARANTINE_BUCKET = aws_s3_bucket.buckets["quarantine"].id
    }
  }
}

# Lambda 2: Free-Tier Streaming Fraud & Ingestion Processor
resource "aws_lambda_function" "kafka_stream_processor" {
  filename         = data.archive_file.stream_processor_zip.output_path
  source_code_hash = data.archive_file.stream_processor_zip.output_base64sha256
  function_name    = "${var.project_name}-stream-processor-${var.environment}"
  role             = aws_iam_role.lambda_exec_role.arn
  handler          = "kafka_stream_processor.lambda_handler"
  runtime          = "python3.12"
  timeout          = 30

  environment {
    variables = {
      BRONZE_S3_BUCKET     = aws_s3_bucket.buckets["bronze"].id
      DYNAMODB_FRAUD_TABLE = aws_dynamodb_table.fraud_alerts.name
    }
  }
}

# Lambda 3: SNS Failure Notifier
resource "aws_lambda_function" "sns_alert" {
  filename         = data.archive_file.sns_alert_zip.output_path
  source_code_hash = data.archive_file.sns_alert_zip.output_base64sha256
  function_name    = "${var.project_name}-sns-notifier-${var.environment}"
  role             = aws_iam_role.lambda_exec_role.arn
  handler          = "sns_alert.lambda_handler"
  runtime          = "python3.12"
  timeout          = 30

  environment {
    variables = {
      SNS_TOPIC_ARN = aws_sns_topic.alerts_topic.arn
    }
  }
}
