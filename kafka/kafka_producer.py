"""
Apache Kafka Producer: ATM & Credit Card Transaction Event Simulator
Produces real-time transaction payloads to Kafka topic 'atm-transactions'.
"""
import os
import sys
import json
import time
import random
from datetime import datetime

try:
    from kafka import KafkaProducer
    KAFKA_AVAILABLE = True
except ImportError:
    KAFKA_AVAILABLE = False

def create_sample_transaction(i):
    """Generate realistic transaction event payload."""
    channels = ["ATM", "CREDIT_CARD", "POS"]
    cities = [
        {"city": "New York", "lat": 40.7128, "lon": -74.0060},
        {"city": "Los Angeles", "lat": 34.0522, "lon": -118.2437},
        {"city": "Chicago", "lat": 41.8781, "lon": -87.6298},
        {"city": "London", "lat": 51.5074, "lon": -0.1278}
    ]
    
    loc = random.choice(cities)
    amount = round(random.uniform(20.0, 1500.0), 2)
    
    # Inject intentional anomaly for testing
    if i % 15 == 0:
        amount = 2500.00
        loc = cities[3] # London anomaly
        
    return {
        "txn_id": f"TXN_{i:06d}",
        "customer_id": f"CUST_{(i % 50) + 1:05d}",
        "card_id": f"CARD_{random.randint(1000, 9999)}",
        "channel": random.choice(channels),
        "amount": amount,
        "currency": "USD",
        "city": loc["city"],
        "latitude": loc["lat"],
        "longitude": loc["lon"],
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

def run_producer(bootstrap_servers='localhost:9092', topic='atm-transactions', count=20, delay_sec=0.5):
    """Produce records to Kafka topic."""
    if not KAFKA_AVAILABLE:
        print("kafka-python library not installed. Simulating event generation for local dry-run.")
        events = [create_sample_transaction(i) for i in range(1, count + 1)]
        print(f"Generated {len(events)} sample Kafka events.")
        return events
        
    print(f"Connecting to Kafka brokers at {bootstrap_servers}...")
    producer = KafkaProducer(
        bootstrap_servers=bootstrap_servers.split(','),
        value_serializer=lambda v: json.dumps(v).encode('utf-8')
    )
    
    print(f"Streaming transactions to Kafka topic: '{topic}'...")
    sent_events = []
    
    for i in range(1, count + 1):
        txn = create_sample_transaction(i)
        producer.send(topic, value=txn)
        sent_events.append(txn)
        print(f"Sent message #{i}: {txn['txn_id']} -> Customer {txn['customer_id']} (${txn['amount']})")
        time.sleep(delay_sec)
        
    producer.flush()
    producer.close()
    print(f"Successfully streamed {count} transaction events to Kafka topic '{topic}'.")
    return sent_events

if __name__ == "__main__":
    servers = os.environ.get('KAFKA_BOOTSTRAP_SERVERS', 'localhost:9092')
    topic = os.environ.get('KAFKA_TOPIC', 'atm-transactions')
    run_producer(bootstrap_servers=servers, topic=topic, count=10, delay_sec=0.1)
