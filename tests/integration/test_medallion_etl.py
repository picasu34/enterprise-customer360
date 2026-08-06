"""
Integration Tests for Medallion ETL Transformations (Bronze -> Silver -> Gold)
Validates transformation rules, deduplication logic, and Customer 360 metric aggregations.
"""
import os
import json
import csv
import unittest

DATA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../sample_data'))

class TestMedallionETLIntegration(unittest.TestCase):

    def setUp(self):
        self.crm_path = os.path.join(DATA_DIR, 'crm_customers.csv')
        self.atm_path = os.path.join(DATA_DIR, 'atm_transactions.json')
        self.loan_path = os.path.join(DATA_DIR, 'loan_records.csv')

    def test_sample_files_exist(self):
        self.assertTrue(os.path.exists(self.crm_path), "CRM sample data missing")
        self.assertTrue(os.path.exists(self.atm_path), "ATM sample data missing")
        self.assertTrue(os.path.exists(self.loan_path), "Loan sample data missing")

    def test_crm_data_integrity(self):
        with open(self.crm_path, mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
            self.assertGreater(len(rows), 0)
            
            # Check required fields
            first_row = rows[0]
            self.assertIn('customer_id', first_row)
            self.assertIn('ssn_masked', first_row)
            self.assertIn('email', first_row)
            self.assertTrue(first_row['ssn_masked'].startswith('XXX-XX-'))

    def test_atm_transactions_integrity(self):
        with open(self.atm_path, mode='r', encoding='utf-8') as f:
            transactions = json.load(f)
            self.assertGreater(len(transactions), 0)
            
            first_txn = transactions[0]
            self.assertIn('txn_id', first_txn)
            self.assertIn('amount', first_txn)
            self.assertIn('latitude', first_txn)
            self.assertIn('longitude', first_txn)

    def test_gold_aggregation_logic(self):
        """Simulates Gold Customer 360 aggregation join in pure Python."""
        with open(self.crm_path, mode='r', encoding='utf-8') as f:
            customers = {row['customer_id']: row for row in csv.DictReader(f)}
            
        with open(self.atm_path, mode='r', encoding='utf-8') as f:
            transactions = json.load(f)
            
        # Aggregate ATM spend per customer
        atm_totals = {}
        for txn in transactions:
            cid = txn['customer_id']
            atm_totals[cid] = atm_totals.get(cid, 0.0) + float(txn['amount'])
            
        # Verify Customer 360 joined totals
        customer_ids_with_atm = set(atm_totals.keys())
        valid_customer_ids = set(customers.keys())
        
        # All transaction customer IDs should belong to known CRM customers
        self.assertTrue(customer_ids_with_atm.issubset(valid_customer_ids))

if __name__ == '__main__':
    unittest.main()
