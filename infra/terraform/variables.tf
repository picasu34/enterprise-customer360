variable "aws_region" {
  description = "AWS region for infrastructure deployment"
  type        = string
  default     = "us-east-1"
}

variable "environment" {
  description = "Deployment environment (dev, staging, prod)"
  type        = string
  default     = "dev"
}

variable "project_name" {
  description = "Project name prefix for resources"
  type        = string
  default     = "enterprise-customer360"
}

variable "kafka_bootstrap_servers" {
  description = "Comma-separated list of Kafka broker endpoints"
  type        = string
  default     = "localhost:9092"
}

variable "kafka_topic" {
  description = "Kafka topic for streaming transactions"
  type        = string
  default     = "atm-transactions"
}

variable "glue_dpu_capacity" {
  description = "Number of DPUs allocated to AWS Glue PySpark jobs"
  type        = number
  default     = 2
}

variable "alert_email" {
  description = "Notification email address for SNS failure alerts"
  type        = string
  default     = "data-ops-alerts@enterprise-bank.com"
}
