"""
AWS Lambda Function: SNS Failure Notifier
Formats pipeline failure events and dispatches alerts to the SNS Alert Topic.
"""
import os
import json
import logging
try:
    import boto3
except ImportError:
    boto3 = None

logger = logging.getLogger()
logger.setLevel(logging.INFO)

def lambda_handler(event, context):
    """
    Formated SNS Alert Dispatcher for Step Functions and Glue Job Failures.
    """
    sns_topic_arn = os.environ.get('SNS_TOPIC_ARN', 'arn:aws:sns:us-east-1:123456789012:enterprise-customer360-alerts')
    sns_client = boto3.client('sns')
    
    error_type = event.get('error', 'PipelineError')
    cause = event.get('cause', 'An unexpected error occurred during state machine execution.')
    pipeline_name = event.get('pipeline_name', 'Customer360_Orchestrator')
    execution_id = event.get('execution_id', 'N/A')
    
    subject = f"[CRITICAL ALERT] Pipeline Execution Failure - {pipeline_name}"
    
    message_body = {
        "NotificationType": "PIPELINE_FAILURE",
        "Pipeline": pipeline_name,
        "ExecutionId": execution_id,
        "Error": error_type,
        "Cause": cause,
        "Timestamp": event.get('timestamp')
    }
    
    logger.info(f"Publishing SNS alert to topic: {sns_topic_arn}")
    
    try:
        response = sns_client.publish(
            TopicArn=sns_topic_arn,
            Subject=subject[:100],
            Message=json.dumps(message_body, indent=2)
        )
        logger.info(f"SNS message published successfully. Message ID: {response.get('MessageId')}")
        return {
            "statusCode": 200,
            "message": "SNS Alert Sent",
            "message_id": response.get('MessageId')
        }
    except Exception as e:
        logger.error(f"Failed to publish SNS message: {str(e)}")
        return {
            "statusCode": 500,
            "error": str(e)
        }
