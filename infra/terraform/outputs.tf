output "s3_buckets" {
  description = "Map of created S3 Bucket names"
  value       = { for k, v in aws_s3_bucket.buckets : k => v.id }
}

output "kafka_bootstrap_servers" {
  description = "Apache Kafka cluster bootstrap servers"
  value       = var.kafka_bootstrap_servers
}

output "kafka_topic" {
  description = "Kafka topic name for streaming transaction ingestion"
  value       = var.kafka_topic
}

output "dynamodb_table_name" {
  description = "Name of the DynamoDB table for real-time fraud alerts"
  value       = aws_dynamodb_table.fraud_alerts.name
}

output "step_functions_arn" {
  description = "ARN of the Customer 360 Step Functions State Machine"
  value       = aws_sfn_state_machine.customer360_orchestrator.arn
}

output "glue_database_name" {
  description = "AWS Glue Catalog Database Name"
  value       = aws_glue_catalog_database.customer360_db.name
}

output "sns_alert_topic_arn" {
  description = "ARN of the SNS Alert Topic"
  value       = aws_sns_topic.alerts_topic.arn
}

output "glue_scripts_bucket_name" {
  description = "Name of the S3 bucket storing Glue PySpark scripts"
  value       = aws_s3_bucket.buckets["scripts"].id
}

output "landing_bucket_name" {
  description = "Name of the landing S3 bucket"
  value       = aws_s3_bucket.buckets["landing"].id
}