"""
Apache Kafka Consumer: Real-Time Fraud Detector & S3 Bronze Micro-Batch Ingestion
Reads events from topic 'atm-transactions', executes sub-second fraud checks writing to DynamoDB,
and persists micro-batches to S3 Bronze storage.
"""
import os
import sys
import json
import math
import logging
from datetime import datetime

try:
    import boto3
except ImportError:
    boto3 = None

try:
    from kafka import KafkaConsumer
    KAFKA_AVAILABLE = True
except ImportError:
    KAFKA_AVAILABLE = False

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("KafkaConsumer")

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

def check_fraud_anomaly(txn):
    """
    Sub-second velocity and distance fraud detection algorithm.
    """
    cust_id = txn.get('customer_id')
    amount = float(txn.get('amount', 0))
    lat = float(txn.get('latitude', 0))
    lon = float(txn.get('longitude', 0))
    ts_str = txn.get('timestamp')
    
    is_fraud = False
    reasons = []
    
    # Rule 1: High Transaction Amount Threshold
    if amount > 1000.0:
        is_fraud = True
        reasons.append(f"High transaction amount: ${amount:.2f}")
        
    # Rule 2: Velocity / Distance Anomaly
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

def process_transaction_event(txn, s3_bucket='customer360-bronze-bucket', dynamodb_table='fraud_alerts_db'):
    """
    Processes single transaction event: checks fraud & persists micro-batch to S3 Bronze.
    """
    logger.info(f"Processing Kafka event: TXN {txn.get('txn_id')} | Customer: {txn.get('customer_id')} | Amount: ${txn.get('amount')}")
    
    # 1. Real-Time Fraud Branch
    is_fraud, reasons = check_fraud_anomaly(txn)
    alert_written = False
    
    if is_fraud:
        logger.warning(f"!!! REAL-TIME FRAUD DETECTED !!! Reasons: {', '.join(reasons)}")
        alert_item = {
            "alert_id": f"ALERT_{txn.get('txn_id')}",
            "customer_id": txn.get('customer_id'),
            "txn_id": txn.get('txn_id'),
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
                table = dynamodb.Table(dynamodb_table)
                table.put_item(Item=alert_item)
                alert_written = True
                logger.info(f"Real-time fraud alert successfully written to DynamoDB table '{dynamodb_table}'")
            except Exception as db_err:
                logger.error(f"DynamoDB Write Error: {str(db_err)}")
                
    # 2. Micro-Batch S3 Bronze Ingestion Branch
    s3_key = f"atm_stream/{txn.get('txn_id')}.json"
    s3_persisted = False
    
    if boto3:
        try:
            s3_client = boto3.client('s3')
            s3_client.put_object(
                Bucket=s3_bucket,
                Key=s3_key,
                Body=json.dumps(txn, indent=2)
            )
            s3_persisted = True
            logger.info(f"Saved micro-batch record to S3 Bronze: s3://{s3_bucket}/{s3_key}")
        except Exception as s3_err:
            logger.error(f"S3 PutObject Error: {str(s3_err)}")
    else:
        logger.info(f"[Dry Run] Micro-batch prepared for S3 Bronze key: {s3_key}")
        
    return {
        "txn_id": txn.get('txn_id'),
        "is_fraud": is_fraud,
        "reasons": reasons,
        "s3_persisted": s3_persisted,
        "alert_written": alert_written
    }

def run_consumer(bootstrap_servers='localhost:9092', topic='atm-transactions', s3_bucket='customer360-bronze-bucket'):
    """
    Main Kafka Consumer Loop.
    """
    if not KAFKA_AVAILABLE:
        logger.warning("kafka-python library not installed. Consumer running in dry-run mode.")
        sample_txn = {
            "txn_id": "TXN_9901",
            "customer_id": "CUST_104",
            "channel": "ATM",
            "amount": 250.00,
            "city": "New York",
            "latitude": 40.7128,
            "longitude": -74.0060,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        res = process_transaction_event(sample_txn, s3_bucket=s3_bucket)
        return [res]
        
    logger.info(f"Connecting Kafka Consumer to {bootstrap_servers} on topic '{topic}'...")
    consumer = KafkaConsumer(
        topic,
        bootstrap_servers=bootstrap_servers.split(','),
        auto_offset_reset='earliest',
        enable_auto_commit=True,
        value_deserializer=lambda m: json.loads(m.decode('utf-8'))
    )
    
    logger.info("Kafka Consumer initialized. Listening for real-time events...")
    results = []
    
    try:
        for message in consumer:
            txn_data = message.value
            res = process_transaction_event(txn_data, s3_bucket=s3_bucket)
            results.append(res)
    except KeyboardInterrupt:
        logger.info("Consumer stopped by user.")
    finally:
        consumer.close()
        
    return results

if __name__ == "__main__":
    servers = os.environ.get('KAFKA_BOOTSTRAP_SERVERS', 'localhost:9092')
    topic_name = os.environ.get('KAFKA_TOPIC', 'atm-transactions')
    bucket_name = os.environ.get('BRONZE_S3_BUCKET', 'customer360-bronze-bucket')
    run_consumer(bootstrap_servers=servers, topic=topic_name, s3_bucket=bucket_name)
