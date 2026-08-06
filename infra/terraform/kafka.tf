# ===================================================================================
# Streaming Ingestion: Apache Kafka / AWS Free-Tier Lambda & DynamoDB
# ===================================================================================

variable "enable_msk_cluster" {
  description = "Set to true to provision AWS MSK Kafka cluster (Paid). Default false for $0.00 AWS Free-Tier Lambda mode."
  type        = bool
  default     = false
}

# Security Group for Local/MSK Kafka brokers
resource "aws_security_group" "kafka_sg" {
  count       = var.enable_msk_cluster ? 1 : 0
  name        = "${var.project_name}-kafka-sg-${var.environment}"
  description = "Security group for Apache Kafka brokers and client consumers"
  vpc_id      = "vpc-12345678"

  ingress {
    from_port   = 9092
    to_port     = 9092
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

# AWS MSK Cluster (Optional - Disabled by default to stay 100% Free Tier)
resource "aws_msk_cluster" "kafka_cluster" {
  count                  = var.enable_msk_cluster ? 1 : 0
  cluster_name           = "${var.project_name}-kafka-${var.environment}"
  kafka_version          = "3.5.1"
  number_of_broker_nodes = 2

  broker_node_group_info {
    instance_type   = "kafka.m5.large"
    client_subnets  = ["subnet-12345678", "subnet-87654321"]
    security_groups = [aws_security_group.kafka_sg[0].id]
  }

  encryption_info {
    encryption_in_transit {
      client_broker = "TLS_PLAINTEXT"
      in_cluster    = true
    }
  }
}

# DynamoDB Table for Sub-Second Real-Time Fraud Alerts (100% Always Free Tier)
resource "aws_dynamodb_table" "fraud_alerts" {
  name         = "fraud_alerts_db"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "alert_id"

  attribute {
    name = "alert_id"
    type = "S"
  }

  attribute {
    name = "customer_id"
    type = "S"
  }

  global_secondary_index {
    name            = "CustomerIndex"
    hash_key        = "customer_id"
    projection_type = "ALL"
  }
}
