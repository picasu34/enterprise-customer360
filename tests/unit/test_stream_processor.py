"""
Unit Tests for Stream Processor Lambda Function (AWS Free-Tier Ingestion)
"""
import sys
import os
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../lambda/stream_processor')))

from kafka_stream_processor import haversine_distance, detect_anomaly, lambda_handler

class TestStreamProcessor(unittest.TestCase):

    def test_haversine_distance(self):
        dist = haversine_distance(40.7128, -74.0060, 34.0522, -118.2437)
        self.assertGreater(dist, 3900)
        self.assertLess(dist, 4000)

    def test_detect_high_amount_fraud(self):
        txn = {
            "txn_id": "TXN_STREAM_001",
            "customer_id": "CUST_001",
            "amount": 1500.0,
            "latitude": 40.7128,
            "longitude": -74.0060,
            "timestamp": "2026-08-06 12:00:00"
        }
        is_fraud, reasons = detect_anomaly(txn)
        self.assertTrue(is_fraud)
        self.assertTrue(any("High transaction amount" in r for r in reasons))

    def test_lambda_handler_dry_run(self):
        event = {
            "records": [
                {
                    "txn_id": "TXN_STREAM_002",
                    "customer_id": "CUST_002",
                    "amount": 150.0,
                    "channel": "ATM",
                    "city": "New York",
                    "latitude": 40.7128,
                    "longitude": -74.0060,
                    "timestamp": "2026-08-06 12:00:00"
                }
            ]
        }
        response = lambda_handler(event, None)
        self.assertEqual(response["statusCode"], 200)
        self.assertEqual(response["processed_records"], 1)
        self.assertEqual(response["fraud_alerts_generated"], 0)

if __name__ == '__main__':
    unittest.main()
