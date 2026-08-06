"""
Synthetic Data Generator for Enterprise Customer 360 Platform
Generates realistic CRM CSV, ATM JSON, and Loan Parquet sample datasets for testing.
"""
import os
import json
import csv
import random
from datetime import datetime, timedelta

DATA_DIR = os.path.dirname(os.path.abspath(__file__))

def generate_crm_customers(num_records=100):
    """Generate synthetic CRM Customer data in CSV format."""
    file_path = os.path.join(DATA_DIR, "crm_customers.csv")
    headers = [
        "customer_id", "first_name", "last_name", "ssn_masked", "email",
        "phone", "city", "state", "zip_code", "segment", "credit_score",
        "created_at", "updated_at"
    ]
    
    first_names = ["James", "Mary", "John", "Patricia", "Robert", "Jennifer", "Michael", "Linda", "William", "Elizabeth"]
    last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez"]
    cities = ["New York", "Los Angeles", "Chicago", "Houston", "Phoenix", "Philadelphia", "San Antonio", "San Diego", "Dallas", "San Jose"]
    states = ["NY", "CA", "IL", "TX", "AZ", "PA", "TX", "CA", "TX", "CA"]
    segments = ["RETAIL", "PREMIUM", "WEALTH", "COMMERCIAL"]
    
    records = []
    base_date = datetime(2023, 1, 1)
    
    for i in range(1, num_records + 1):
        cust_id = f"CUST{i:05d}"
        fn = random.choice(first_names)
        ln = random.choice(last_names)
        ssn = f"XXX-XX-{random.randint(1000, 9999)}"
        email = f"{fn.lower()}.{ln.lower()}{i}@example.com"
        phone = f"+1-555-{random.randint(100,999):03d}-{random.randint(1000,9999):04d}"
        idx = random.randint(0, len(cities) - 1)
        city = cities[idx]
        state = states[idx]
        zip_code = f"{random.randint(10000, 99999):05d}"
        segment = random.choice(segments)
        credit_score = random.randint(580, 850)
        
        created = base_date + timedelta(days=random.randint(0, 500))
        updated = created + timedelta(days=random.randint(0, 100))
        
        records.append({
            "customer_id": cust_id,
            "first_name": fn,
            "last_name": ln,
            "ssn_masked": ssn,
            "email": email,
            "phone": phone,
            "city": city,
            "state": state,
            "zip_code": zip_code,
            "segment": segment,
            "credit_score": credit_score,
            "created_at": created.strftime("%Y-%m-%d %H:%M:%S"),
            "updated_at": updated.strftime("%Y-%m-%d %H:%M:%S")
        })
        
    with open(file_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(records)
        
    print(f"Generated {num_records} CRM customer records at {file_path}")
    return records

def generate_atm_transactions(customers, num_records=200):
    """Generate synthetic ATM transactions in NDJSON / JSON format."""
    file_path = os.path.join(DATA_DIR, "atm_transactions.json")
    
    locations = [
        {"city": "New York", "lat": 40.7128, "lon": -74.0060},
        {"city": "Los Angeles", "lat": 34.0522, "lon": -118.2437},
        {"city": "Chicago", "lat": 41.8781, "lon": -87.6298},
        {"city": "London", "lat": 51.5074, "lon": -0.1278}, # Far location for anomaly testing
        {"city": "Tokyo", "lat": 35.6762, "lon": 139.6503}
    ]
    
    records = []
    base_time = datetime.now() - timedelta(days=2)
    
    for i in range(1, num_records + 1):
        cust = random.choice(customers)
        loc = random.choice(locations)
        
        # Inject velocity anomaly for first few customers to test fraud detector
        if i <= 5:
            loc = locations[3] # London
            
        txn_time = base_time + timedelta(minutes=i * 10)
        amount = round(random.uniform(20.0, 1500.0), 2)
        status = "COMPLETED" if amount < 1200 else "FLAGGED"
        
        records.append({
            "txn_id": f"TXN_ATM_{i:06d}",
            "customer_id": cust["customer_id"],
            "card_id": f"CARD_{random.randint(1000, 9999)}",
            "channel": "ATM",
            "amount": amount,
            "currency": "USD",
            "city": loc["city"],
            "latitude": loc["lat"],
            "longitude": loc["lon"],
            "txn_timestamp": txn_time.isoformat(),
            "status": status
        })
        
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2)
        
    print(f"Generated {num_records} ATM transaction records at {file_path}")
    return records

def generate_loan_records(customers, num_records=80):
    """Generate synthetic Core Banking Loan records."""
    csv_file_path = os.path.join(DATA_DIR, "loan_records.csv")
    parquet_file_path = os.path.join(DATA_DIR, "loan_records.parquet")
    
    loan_types = ["MORTGAGE", "AUTO", "PERSONAL", "HELOC", "STUDENT"]
    statuses = ["ACTIVE", "PAID_OFF", "DELINQUENT", "DEFAULT"]
    
    records = []
    base_date = datetime(2021, 1, 1)
    
    for i in range(1, num_records + 1):
        cust = random.choice(customers)
        loan_type = random.choice(loan_types)
        principal = round(random.uniform(5000.0, 450000.0), 2)
        interest_rate = round(random.uniform(3.2, 12.5), 2)
        term_months = random.choice([12, 36, 60, 180, 360])
        status = random.choice(statuses)
        issue_date = base_date + timedelta(days=random.randint(0, 800))
        
        records.append({
            "loan_id": f"LOAN_{i:05d}",
            "customer_id": cust["customer_id"],
            "loan_type": loan_type,
            "principal_amount": principal,
            "interest_rate": interest_rate,
            "term_months": term_months,
            "outstanding_balance": round(principal * random.uniform(0.1, 0.95), 2),
            "status": status,
            "issue_date": issue_date.strftime("%Y-%m-%d")
        })
        
    # Write CSV version
    headers = list(records[0].keys())
    with open(csv_file_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(records)
        
    # Attempt Parquet generation if pandas/pyarrow is available, otherwise CSV serves as baseline
    try:
        import pandas as pd
        df = pd.DataFrame(records)
        df.to_parquet(parquet_file_path, index=False)
        print(f"Generated {num_records} Loan Parquet records at {parquet_file_path}")
    except ImportError:
        print(f"pandas/pyarrow not installed. Generated CSV fallback at {csv_file_path}")
        
    return records

if __name__ == "__main__":
    os.makedirs(DATA_DIR, exist_ok=True)
    custs = generate_crm_customers(100)
    generate_atm_transactions(custs, 200)
    generate_loan_records(custs, 80)
