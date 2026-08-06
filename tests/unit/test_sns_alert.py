"""
Unit Tests for SNS Alert Notifier Lambda Function
"""
import sys
import os
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../lambda/notifier')))

from sns_alert import lambda_handler

class TestSnsAlert(unittest.TestCase):

    def test_lambda_handler_success(self):
        mock_sns = MagicMock()
        mock_sns.publish.return_value = {'MessageId': 'msg-12345'}
        
        with patch('sns_alert.boto3') as mock_boto:
            mock_boto.client.return_value = mock_sns
            
            event = {
                "error": "GlueJobFailed",
                "cause": "Spark OutOfMemoryError",
                "pipeline_name": "Customer360_Orchestrator",
                "execution_id": "exec-abc-987"
            }
            
            response = lambda_handler(event, None)
            self.assertEqual(response['statusCode'], 200)
            self.assertEqual(response['message_id'], 'msg-12345')

if __name__ == '__main__':
    unittest.main()
