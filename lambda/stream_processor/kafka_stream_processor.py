"""
AWS Lambda Function: Streaming Ingestion & Real-Time Fraud Processor (Free-Tier Mode)
Processes transaction events, writes sub-second fraud alerts to DynamoDB,
and flushes micro-batch records to S3 Bronze storage.
"""
import os
import json
import math
import logging
from datetime import datetime

try:
    import boto3
except ImportError:
    boto3 = None

logger = logging.getLogger()
logger.setLevel(logging.INFO)

USER_LAST_LOCATION = {}

def haversine_distance(lat1, lon1, lat2, lon2):
    """Calculate distance in kilometers between two lat/lon coordinates."""
    R = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat / 2) ** 2 +
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

def detect_anomaly(txn):
    """
    Sub-second velocity and distance fraud detection logic.
    """
    cust_id = txn.get('customer_id')
    amount = float(txn.get('amount', 0))
    lat = float(txn.get('latitude', 0))
    lon = float(txn.get('longitude', 0))
    ts_str = txn.get('timestamp')
    
    is_fraud = False
    reasons = []
    
    # Check 1: High transaction amount threshold
    if amount > 1000.0:
        is_fraud = True
        reasons.append(f"High transaction amount: ${amount:.2f}")
        
    # Check 2: Impossible travel velocity check
    if cust_id in USER_LAST_LOCATION:
        last = USER_LAST_LOCATION[cust_id]
        dist_km = haversine_distance(last['lat'], last['lon'], lat, lon)
        try:
            curr_time = datetime.strptime(ts_str, "%Y-%m-%d %H:%M:%S") if isinstance(ts_str, str) else datetime.now()
            last_time = datetime.strptime(last['ts'], "%Y-%m-%d %H:%M:%S") if isinstance(last['ts'], str) else curr_time
            time_diff_hours = max((curr_time - last_time).total_seconds() / 3600.0, 0.001)
            speed_kmh = dist_km / time_diff_hours
            
            if dist_km > 500 and speed_kmh > 900:
                is_fraud = True
                reasons.append(f"Impossible travel speed: {speed_kmh:.0f} km/h over {dist_km:.1f} km")
        except Exception as e:
            logger.warning(f"Error computing velocity speed: {str(e)}")
            
    USER_LAST_LOCATION[cust_id] = {'lat': lat, 'lon': lon, 'ts': ts_str}
    return is_fraud, reasons

def lambda_handler(event, context):
    """
    Lambda entry point for HTTP API / EventBridge / direct invocation streaming payloads.
    """
    bronze_bucket = os.environ.get('BRONZE_S3_BUCKET', 'enterprise-customer360-bronze')
    table_name = os.environ.get('DYNAMODB_FRAUD_TABLE', 'fraud_alerts_db')
    
    # Extract records list or single event payload
    records = event.get('records', [event]) if isinstance(event, dict) else [event]
    logger.info(f"Stream Processor Lambda invoked with {len(records)} transaction record(s).")
    
    processed_count = 0
    fraud_count = 0
    
    for txn in records:
        if not isinstance(txn, dict) or 'txn_id' not in txn:
            continue
            
        processed_count += 1
        txn_id = txn['txn_id']
        cust_id = txn.get('customer_id')
        
        # 1. Real-time Fraud Anomaly Check
        is_fraud, reasons = detect_anomaly(txn)
        
        if is_fraud:
            fraud_count += 1
            logger.warning(f"Fraud detected for {txn_id} ({cust_id}): {', '.join(reasons)}")
            
            alert_item = {
                "alert_id": f"ALERT_{txn_id}",
                "customer_id": cust_id,
                "txn_id": txn_id,
                "amount": str(txn.get('amount')),
                "channel": txn.get('channel', 'ATM'),
                "city": txn.get('city', 'UNKNOWN'),
                "fraud_reasons": ", ".join(reasons),
                "flagged_at": datetime.now().isoformat(),
                "status": "FLAGGED"
            }
            
            if boto3:
                try:
                    dynamodb = boto3.resource('dynamodb')
                    table = dynamodb.Table(table_name)
                    table.put_item(Item=alert_item)
                except Exception as db_err:
                    logger.error(f"DynamoDB Write Error: {str(db_err)}")
                    
        # 2. Micro-batch write to S3 Bronze Bucket ($0.00 cost within Free Tier)
        if boto3:
            try:
                s3_client = boto3.client('s3')
                s3_key = f"atm_stream/{txn_id}.json"
                s3_client.put_object(
                    Bucket=bronze_bucket,
                    Key=s3_key,
                    Body=json.dumps(txn, indent=2)
                )
            except Exception as s3_err:
                logger.error(f"S3 PutObject Error: {str(s3_err)}")
                
    return {
        "statusCode": 200,
        "processed_records": processed_count,
        "fraud_alerts_generated": fraud_count,
        "status": "SUCCESS"
    }
