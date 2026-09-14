# ===================================================================================
# Amazon Managed Workflows for Apache Airflow (AWS MWAA) Environment
# ===================================================================================

resource "aws_mwaa_environment" "c360_mwaa" {
  name               = "${var.project_name}-mwaa-${var.environment}"
  airflow_version    = "2.8.1"
  environment_class  = "mw1.small" # Production Airflow Worker Class
  execution_role_arn = aws_iam_role.mwaa_execution_role.arn

  dag_s3_path = "dags/"
  source_bucket_arn = aws_s3_bucket.buckets["scripts"].arn

  network_configuration {
    security_group_ids = [aws_security_group.mwaa_sg.id]
    subnet_ids         = var.private_subnet_ids
  }

  logging_configuration {
    dag_processing_logs {
      enabled   = true
      log_level = "INFO"
    }
    scheduler_logs {
      enabled   = true
      log_level = "INFO"
    }
    task_logs {
      enabled   = true
      log_level = "INFO"
    }
    worker_logs {
      enabled   = true
      log_level = "INFO"
    }
    webserver_logs {
      enabled   = true
      log_level = "INFO"
    }
  }

  webserver_access_mode = "PUBLIC_ONLY" # Securable via IP Whitelisting / VPN
}

# IAM Execution Role for MWAA to trigger Glue, Lambda, S3, & SNS
resource "aws_iam_role" "mwaa_execution_role" {
  name = "${var.project_name}-mwaa-execution-role-${var.environment}"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action    = "sts:AssumeRole"
        Effect    = "Allow"
        Principal = { Service = ["airflow.amazonaws.com", "airflow-env.amazonaws.com"] }
      }
    ]
  })
}
