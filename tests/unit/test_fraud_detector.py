"""
Unit Tests for Stream Fraud Detector Lambda Function
"""
import sys
import os
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../lambda/fraud_detector')))

from stream_fraud_check import haversine_distance, detect_anomaly

class TestFraudDetector(unittest.TestCase):

    def test_haversine_distance(self):
        # Distance between New York (40.7128, -74.0060) and Los Angeles (34.0522, -118.2437) ~ 3935 km
        dist = haversine_distance(40.7128, -74.0060, 34.0522, -118.2437)
        self.assertGreater(dist, 3900)
        self.assertLess(dist, 4000)

    def test_detect_high_amount_anomaly(self):
        record = {
            "customer_id": "CUST00001",
            "txn_id": "TXN001",
            "amount": 2500.0,
            "latitude": 40.7128,
            "longitude": -74.0060,
            "txn_timestamp": "2026-08-05T12:00:00"
        }
        is_fraud, reasons = detect_anomaly(record)
        self.assertTrue(is_fraud)
        self.assertTrue(any("High transaction amount" in r for r in reasons))

    def test_detect_impossible_travel_anomaly(self):
        rec1 = {
            "customer_id": "CUST00002",
            "txn_id": "TXN002",
            "amount": 100.0,
            "latitude": 40.7128, # New York
            "longitude": -74.0060,
            "txn_timestamp": "2026-08-05T12:00:00"
        }
        detect_anomaly(rec1)
        
        # 5 minutes later in London (impossible velocity)
        rec2 = {
            "customer_id": "CUST00002",
            "txn_id": "TXN003",
            "amount": 100.0,
            "latitude": 51.5074, # London
            "longitude": -0.1278,
            "txn_timestamp": "2026-08-05T12:05:00"
        }
        is_fraud, reasons = detect_anomaly(rec2)
        self.assertTrue(is_fraud)
        self.assertTrue(any("Impossible travel" in r for r in reasons))

if __name__ == '__main__':
    unittest.main()
