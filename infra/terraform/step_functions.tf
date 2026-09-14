# ===================================================================================
# AWS Step Functions State Machine Orchestrator
# ===================================================================================

resource "aws_iam_role" "step_functions_role" {
  name = "${var.project_name}-sfn-role-${var.environment}"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Action    = "sts:AssumeRole"
      Effect    = "Allow"
      Principal = { Service = "states.amazonaws.com" }
    }]
  })
}

resource "aws_iam_role_policy" "step_functions_policy" {
  name = "${var.project_name}-sfn-policy"
  role = aws_iam_role.step_functions_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect   = "Allow"
        Action   = ["lambda:InvokeFunction"]
        Resource = "*"
      },
      {
        Effect   = "Allow"
        Action   = ["glue:StartJobRun", "glue:GetJobRun", "glue:BatchStopJobRun", "glue:StartDataQualityRulesetEvaluationRun", "glue:GetDataQualityRulesetEvaluationRun", "glue:GetTable", "glue:GetDatabase"]
        Resource = "*"
      },
      {
        Effect   = "Allow"
        Action   = ["iam:PassRole"]
        Resource = "*"
      },
      {
        Effect   = "Allow"
        Action   = ["sns:Publish"]
        Resource = aws_sns_topic.alerts_topic.arn
      }
    ]
  })
}

resource "aws_sfn_state_machine" "customer360_orchestrator" {
  name     = "${var.project_name}-orchestrator-${var.environment}"
  role_arn = aws_iam_role.step_functions_role.arn

  definition = templatefile("${path.module}/../../stepfunctions/customer360_orchestrator.json", {
    FileValidatorLambdaArn = aws_lambda_function.file_validator.arn
    SnsNotifierLambdaArn   = aws_lambda_function.sns_alert.arn
    GlueExecRoleArn        = aws_iam_role.glue_exec_role.arn
    BronzeIngestJobName    = aws_glue_job.bronze_ingest.name
    SilverCleanseJobName   = aws_glue_job.silver_cleanse.name
    GoldCustomer360JobName = aws_glue_job.gold_customer360.name
    BronzeBucketName       = aws_s3_bucket.buckets["bronze"].id
    SilverBucketName       = aws_s3_bucket.buckets["silver"].id
    GoldBucketName         = aws_s3_bucket.buckets["gold"].id
  })
}
