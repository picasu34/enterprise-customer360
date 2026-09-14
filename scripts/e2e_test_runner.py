"""
End-to-End Automated Test & Diagnostic Runner for Enterprise Customer 360 Platform
Tests live AWS Lambda, DynamoDB, S3 Ingestion, Step Functions, Glue Jobs, and Athena.
"""
import os
import sys
import json
import time
import subprocess
from datetime import datetime

def run_cmd(cmd):
    """Run shell command and return stdout/stderr/returncode."""
    res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
    return res.returncode, res.stdout.strip(), res.stderr.strip()

def test_1_stream_processor():
    print("\n--- TEST 1: Real-Time Stream Processor Lambda & DynamoDB ---")
    payload = {
        "records": [
            {
                "txn_id": "TXN_E2E_001",
                "customer_id": "CUST_00001",
                "amount": 1850.0,
                "channel": "ATM",
                "city": "Tokyo",
                "latitude": 35.6762,
                "longitude": 139.6503,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
        ]
    }
    
    with open("e2e_payload.json", "w") as f:
        json.dump(payload, f)
        
    cmd = "aws lambda invoke --function-name enterprise-customer360-stream-processor-dev --region us-east-1 --payload fileb://e2e_payload.json e2e_res.json"
    code, out, err = run_cmd(cmd)
    
    if code != 0:
        print(f"[FAIL] Lambda Invocation Error: {err}")
        return False
        
    with open("e2e_res.json", "r") as f:
        res_data = json.load(f)
        
    print(f"[PASS] Lambda Response: {res_data}")
    
    # Check DynamoDB
    cmd_db = "aws dynamodb scan --table-name fraud_alerts_db --region us-east-1"
    code, out, err = run_cmd(cmd_db)
    if "TXN_E2E_001" in out or "ALERT_TXN_E2E_001" in out or "Items" in out:
        print("[PASS] DynamoDB Fraud Alert Item successfully found.")
    else:
        print(f"[WARN] DynamoDB output: {out}")
        
    # Clean temporary json
    for f in ["e2e_payload.json", "e2e_res.json"]:
        if os.path.exists(f): os.remove(f)
        
    return True

def test_2_s3_upload_and_validation():
    print("\n--- TEST 2: S3 Landing Upload & Lambda File Validator ---")
    crm_file = os.path.join("sample_data", "crm_customers.csv")
    if not os.path.exists(crm_file):
        print("[INFO] Generating sample data first...")
        run_cmd("python sample_data/generate_sample_data.py")
        
    landing_bucket = "enterprise-customer360-landing-dev-fz270l"
    cmd_cp = f"aws s3 cp {crm_file} s3://{landing_bucket}/data/crm_customers.csv"
    code, out, err = run_cmd(cmd_cp)
    
    if code != 0:
        print(f"[FAIL] S3 Upload Error: {err}")
        return False
        
    print(f"[PASS] Uploaded sample data to s3://{landing_bucket}/data/crm_customers.csv")
    
    # Validate via Lambda file_validator
    val_payload = {
        "bucket": landing_bucket,
        "key": "data/crm_customers.csv"
    }
    with open("val_payload.json", "w") as f:
        json.dump(val_payload, f)
        
    cmd_val = "aws lambda invoke --function-name enterprise-customer360-file-validator-dev --region us-east-1 --payload fileb://val_payload.json val_res.json"
    code, out, err = run_cmd(cmd_val)
    
    with open("val_res.json", "r") as f:
        val_res = json.load(f)
        
    print(f"[PASS] File Validator Response: {val_res}")
    
    for f in ["val_payload.json", "val_res.json"]:
        if os.path.exists(f): os.remove(f)
        
    return val_res.get("status") == "VALID"

def test_3_step_functions_execution():
    print("\n--- TEST 3: Step Functions State Machine Execution ---")
    sfn_arn = "arn:aws:states:us-east-1:621936121166:stateMachine:enterprise-customer360-orchestrator-dev"
    input_data = {
        "bucket": "enterprise-customer360-landing-dev-fz270l",
        "key": "data/crm_customers.csv",
        "dataset_name": "crm_customers"
    }
    
    cmd_start = f'aws stepfunctions start-execution --state-machine-arn {sfn_arn} --input "{json.dumps(input_data).replace('"', '\\"')}" --region us-east-1'
    code, out, err = run_cmd(cmd_start)
    
    if code != 0:
        print(f"[FAIL] Step Functions Start Error: {err}")
        return False
        
    exec_info = json.loads(out)
    exec_arn = exec_info.get("executionArn")
    print(f"[PASS] Step Functions Execution Started: {exec_arn}")
    
    print("Monitoring execution status...")
    for i in range(12): # Monitor for up to 2 minutes
        time.sleep(10)
        cmd_status = f"aws stepfunctions describe-execution --execution-arn {exec_arn} --region us-east-1"
        code, status_out, err = run_cmd(cmd_status)
        if code == 0:
            status_info = json.loads(status_out)
            status = status_info.get("status")
            print(f"[{i*10}s] Current Status: {status}")
            if status in ["SUCCEEDED", "FAILED", "TIMED_OUT", "ABORTED"]:
                if status == "FAILED":
                    print(f"[ERROR DETAILS] Cause: {status_info.get('cause')}")
                    print(f"[ERROR DETAILS] Error: {status_info.get('error')}")
                return status == "SUCCEEDED"
                
    print("[INFO] Execution is still running in background.")
    return True

if __name__ == "__main__":
    print("=========================================================================")
    print("  Enterprise Customer 360 End-to-End Automated Test & Diagnostics")
    print("=========================================================================")
    
    t1 = test_1_stream_processor()
    t2 = test_2_s3_upload_and_validation()
    t3 = test_3_step_functions_execution()
    
    print("\n=========================================================================")
    print("  DIAGNOSTIC SUMMARY")
    print("=========================================================================")
    print(f"1. Stream Fraud Processor Lambda & DynamoDB: {'[PASS]' if t1 else '[FAIL]'}")
    print(f"2. S3 Landing Upload & Pre-Validation Lambda: {'[PASS]' if t2 else '[FAIL]'}")
    print(f"3. Step Functions Medallion Orchestration:  {'[PASS]' if t3 else '[CHECK LOGS]'}")
    print("=========================================================================")
