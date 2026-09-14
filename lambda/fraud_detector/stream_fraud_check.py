"""
AWS Lambda Function: Stream Fraud Detector
Processes real-time ATM & Credit Card transaction records from Amazon Kinesis Data Streams.
Detects velocity and geographical anomalies, writing sub-second fraud alerts to DynamoDB.
"""
import os
import json
import base64
import math
import logging
from datetime import datetime
try:
    import boto3
except ImportError:
    boto3 = None

logger = logging.getLogger()
logger.setLevel(logging.INFO)

# In-memory location cache for velocity calculation within shard processing window
USER_LAST_LOCATION = {}

def haversine_distance(lat1, lon1, lat2, lon2):
    """Calculate distance in kilometers between two lat/lon coordinates."""
    R = 6371.0 # Earth radius in km
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat / 2) ** 2 +
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

def detect_anomaly(record):
    """
    Evaluates record for velocity/distance fraud patterns.
    """
    cust_id = record.get('customer_id')
    amount = float(record.get('amount', 0))
    lat = float(record.get('latitude', 0))
    lon = float(record.get('longitude', 0))
    ts_str = record.get('txn_timestamp')
    
    is_fraud = False
    reasons = []
    
    # Check 1: High transaction amount threshold
    if amount > 1000.0:
        is_fraud = True
        reasons.append(f"High transaction amount: ${amount}")
        
    # Check 2: Impossible travel velocity check
    if cust_id in USER_LAST_LOCATION:
        last = USER_LAST_LOCATION[cust_id]
        dist_km = haversine_distance(last['lat'], last['lon'], lat, lon)
        
        try:
            current_time = datetime.fromisoformat(ts_str)
            last_time = datetime.fromisoformat(last['ts'])
            time_diff_hours = max((current_time - last_time).total_seconds() / 3600.0, 0.001)
            speed_kmh = dist_km / time_diff_hours
            
            if dist_km > 500 and speed_kmh > 900: # Speed greater than commercial airliner
                is_fraud = True
                reasons.append(f"Impossible travel: {dist_km:.1f}km in {time_diff_hours*60:.1f}mins ({speed_kmh:.0f} km/h)")
        except Exception as e:
            logger.warning(f"Timestamp calculation error: {str(e)}")
            
    # Update cache
    USER_LAST_LOCATION[cust_id] = {'lat': lat, 'lon': lon, 'ts': ts_str}
    
    return is_fraud, reasons

def lambda_handler(event, context):
    """
    Kinesis Stream Consumer Lambda Handler.
    """
    table_name = os.environ.get('DYNAMODB_FRAUD_TABLE', 'fraud_alerts_db')
    dynamodb = boto3.resource('dynamodb')
    table = dynamodb.Table(table_name)
    
    records = event.get('Records', [])
    logger.info(f"Received {len(records)} Kinesis records for real-time fraud inspection.")
    
    fraud_count = 0
    
    for kinesis_record in records:
        try:
            payload_bytes = base64.b64decode(kinesis_record['kinesis']['data'])
            payload = json.loads(payload_bytes.decode('utf-8'))
            
            is_fraud, reasons = detect_anomaly(payload)
            
            if is_fraud:
                fraud_count += 1
                alert_item = {
                    "alert_id": f"ALERT_{payload.get('txn_id')}",
                    "customer_id": payload.get('customer_id'),
                    "txn_id": payload.get('txn_id'),
                    "amount": str(payload.get('amount')),
                    "channel": payload.get('channel', 'ATM'),
                    "city": payload.get('city', 'UNKNOWN'),
                    "fraud_reasons": ", ".join(reasons),
                    "flagged_at": datetime.now().isoformat(),
                    "status": "FLAGGED"
                }
                
                # Write alert to DynamoDB
                try:
                    table.put_item(Item=alert_item)
                    logger.warning(f"FRAUD ALERT WRITTEN TO DYNAMODB: {alert_item}")
                except Exception as db_err:
                    logger.error(f"DynamoDB PutItem error: {str(db_err)}")
                    
        except Exception as err:
            logger.error(f"Error parsing Kinesis record: {str(err)}")
            
    return {
        "statusCode": 200,
        "processed_records": len(records),
        "fraud_alerts_generated": fraud_count
        print("Lamda completed")
    }
