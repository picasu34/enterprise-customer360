"""
Unit Tests for Apache Kafka Streaming Producer and Consumer Logic
"""
import sys
import os
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../kafka')))

from kafka_producer import create_sample_transaction, run_producer
from kafka_consumer import haversine_distance, check_fraud_anomaly, process_transaction_event

class TestKafkaStreaming(unittest.TestCase):

    def test_create_sample_transaction(self):
        txn = create_sample_transaction(10)
        self.assertIn("txn_id", txn)
        self.assertIn("customer_id", txn)
        self.assertIn("amount", txn)
        self.assertIn("channel", txn)
        self.assertIn("timestamp", txn)
        self.assertEqual(txn["txn_id"], "TXN_000010")

    def test_haversine_distance_calculation(self):
        # Distance NY to LA ~ 3935 km
        dist = haversine_distance(40.7128, -74.0060, 34.0522, -118.2437)
        self.assertGreater(dist, 3900)
        self.assertLess(dist, 4000)

    def test_check_fraud_anomaly_high_amount(self):
        txn = {
            "txn_id": "TXN_9999",
            "customer_id": "CUST_00001",
            "amount": 3500.00,
            "latitude": 40.7128,
            "longitude": -74.0060,
            "timestamp": "2026-08-06 12:00:00"
        }
        is_fraud, reasons = check_fraud_anomaly(txn)
        self.assertTrue(is_fraud)
        self.assertTrue(any("High transaction amount" in r for r in reasons))

    def test_process_transaction_event_dry_run(self):
        txn = {
            "txn_id": "TXN_8888",
            "customer_id": "CUST_00002",
            "amount": 250.00,
            "channel": "ATM",
            "latitude": 40.7128,
            "longitude": -74.0060,
            "timestamp": "2026-08-06 12:00:00"
        }
        res = process_transaction_event(txn, s3_bucket='test-bronze-bucket')
        self.assertEqual(res["txn_id"], "TXN_8888")
        self.assertFalse(res["is_fraud"])

if __name__ == '__main__':
    unittest.main()
