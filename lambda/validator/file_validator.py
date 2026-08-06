"""
AWS Lambda Function: File Validator & Schema Inspector
Validates incoming file structures, headers, and extensions from S3 landing zone.
Routes corrupt or invalid schema files to the quarantine bucket.
"""
import os
import json
import logging
import csv
import io
try:
    import boto3
except ImportError:
    boto3 = None

logger = logging.getLogger()
logger.setLevel(logging.INFO)

REQUIRED_HEADERS = {
    "crm_customers": ["customer_id", "first_name", "last_name", "ssn_masked", "email"],
    "loan_records": ["loan_id", "customer_id", "loan_type", "principal_amount", "status"]
}

def validate_s3_file(s3_client, bucket, key):
    """
    Validates S3 object format and header integrity.
    """
    ext = os.path.splitext(key)[-1].lower()
    
    if ext not in [".csv", ".json", ".parquet"]:
        return False, f"Unsupported file extension: {ext}"
        
    try:
        response = s3_client.get_object(Bucket=bucket, Key=key)
        body = response['Body'].read()
        
        if len(body) == 0:
            return False, "File is empty (0 bytes)"
            
        if ext == ".csv":
            content = body.decode('utf-8')
            reader = csv.reader(io.StringIO(content))
            header = next(reader, None)
            
            if not header:
                return False, "CSV header missing or unparseable"
                
            # Determine dataset type from filename/key
            dataset_name = None
            for dt in REQUIRED_HEADERS.keys():
                if dt in key.lower():
                    dataset_name = dt
                    break
                    
            if dataset_name:
                missing = [col for col in REQUIRED_HEADERS[dataset_name] if col not in header]
                if missing:
                    return False, f"Missing required columns for {dataset_name}: {missing}"
                    
        elif ext == ".json":
            try:
                data = json.loads(body.decode('utf-8'))
                if not data:
                    return False, "JSON content is empty or null"
            except Exception as e:
                return False, f"Invalid JSON payload: {str(e)}"
                
        return True, "Validation successful"
        
    except Exception as e:
        logger.error(f"Error reading S3 object {bucket}/{key}: {str(e)}")
        return False, f"S3 Read Error: {str(e)}"

def lambda_handler(event, context):
    """
    Lambda entry point invoked by Step Functions or S3 EventBridge.
    """
    s3_client = boto3.client('s3')
    
    # Extract bucket and key from EventBridge or direct Step Function input
    bucket = event.get('bucket') or event.get('detail', {}).get('bucket', {}).get('name')
    key = event.get('key') or event.get('detail', {}).get('object', {}).get('key')
    quarantine_bucket = os.environ.get('QUARANTINE_BUCKET', 'enterprise-customer360-quarantine')
    
    logger.info(f"Starting pre-validation for S3 object: s3://{bucket}/{key}")
    
    if not bucket or not key:
        return {
            "statusCode": 400,
            "status": "CORRUPT",
            "reason": "Missing 'bucket' or 'key' parameter in event payload"
        }
        
    is_valid, reason = validate_s3_file(s3_client, bucket, key)
    
    if not is_valid:
        logger.warning(f"Validation failed for s3://{bucket}/{key}. Reason: {reason}")
        
        # Route to quarantine bucket
        quarantine_key = f"quarantine/{os.path.basename(key)}"
        try:
            s3_client.copy_object(
                CopySource={'Bucket': bucket, 'Key': key},
                Bucket=quarantine_bucket,
                Key=quarantine_key
            )
            logger.info(f"Moved corrupted object to s3://{quarantine_bucket}/{quarantine_key}")
        except Exception as copy_err:
            logger.error(f"Failed to copy to quarantine bucket: {str(copy_err)}")
            
        return {
            "statusCode": 422,
            "status": "CORRUPT",
            "bucket": bucket,
            "key": key,
            "quarantine_location": f"s3://{quarantine_bucket}/{quarantine_key}",
            "reason": reason
        }
        
    logger.info(f"File s3://{bucket}/{key} successfully validated.")
    return {
        "statusCode": 200,
        "status": "VALID",
        "bucket": bucket,
        "key": key,
        "reason": reason
    }
