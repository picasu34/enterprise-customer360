"""
Unit Tests for S3 File Validator Lambda Function
"""
import sys
import os
import unittest
from unittest.mock import MagicMock

# Add lambda directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../lambda/validator')))

from file_validator import validate_s3_file, lambda_handler

class TestFileValidator(unittest.TestCase):

    def test_invalid_extension(self):
        mock_s3 = MagicMock()
        is_valid, reason = validate_s3_file(mock_s3, "test-bucket", "data/unsupported.txt")
        self.assertFalse(is_valid)
        self.assertIn("Unsupported file extension", reason)

    def test_valid_csv_file(self):
        mock_s3 = MagicMock()
        csv_data = "customer_id,first_name,last_name,ssn_masked,email\nCUST001,John,Doe,XXX-XX-1234,john@example.com"
        mock_s3.get_object.return_value = {
            'Body': MagicMock(read=lambda: csv_data.encode('utf-8'))
        }
        is_valid, reason = validate_s3_file(mock_s3, "test-bucket", "crm_customers.csv")
        self.assertTrue(is_valid)

    def test_missing_csv_columns(self):
        mock_s3 = MagicMock()
        csv_data = "customer_id,first_name\nCUST001,John"
        mock_s3.get_object.return_value = {
            'Body': MagicMock(read=lambda: csv_data.encode('utf-8'))
        }
        is_valid, reason = validate_s3_file(mock_s3, "test-bucket", "crm_customers.csv")
        self.assertFalse(is_valid)
        self.assertIn("Missing required columns", reason)

    def test_valid_json_file(self):
        mock_s3 = MagicMock()
        json_data = '[{"txn_id": "TXN001", "amount": 150.0}]'
        mock_s3.get_object.return_value = {
            'Body': MagicMock(read=lambda: json_data.encode('utf-8'))
        }
        is_valid, reason = validate_s3_file(mock_s3, "test-bucket", "atm_transactions.json")
        self.assertTrue(is_valid)

if __name__ == '__main__':
    unittest.main()
