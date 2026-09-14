# PowerShell Task Runner for Enterprise Customer 360 Platform

param (
    [string]$Task = "help"
)

switch ($Task.ToLower()) {
    "setup" {
        Write-Host "Installing Python dependencies..." -ForegroundColor Green
        python -m pip install --upgrade pip
        pip install kafka-python pytest boto3 pandas pyarrow
    }
    "generate" {
        Write-Host "Generating synthetic datasets..." -ForegroundColor Green
        python sample_data/generate_sample_data.py
    }
    "test" {
        Write-Host "Running Unit Tests..." -ForegroundColor Green
        python -m unittest discover -s tests/unit -p "test_*.py"
        Write-Host "Running Integration Tests..." -ForegroundColor Green
        python -m unittest discover -s tests/integration -p "test_*.py"
    }
    "producer" {
        Write-Host "Running Kafka Producer Simulator..." -ForegroundColor Green
        python kafka/kafka_producer.py
    }
    "consumer" {
        Write-Host "Running Kafka Consumer & Fraud Detector..." -ForegroundColor Green
        python kafka/kafka_consumer.py
    }
    "tf-validate" {
        Write-Host "Validating Terraform Infrastructure..." -ForegroundColor Green
        Push-Location infra/terraform
        terraform validate
        Pop-Location
    }
    "sync" {
        Write-Host "Syncing PySpark ETL Scripts to AWS S3..." -ForegroundColor Green
        aws s3 sync glue/jobs/ s3://enterprise-customer360-scripts-dev-fz270l/scripts/ --delete
    }
    default {
        Write-Host "==========================================================" -ForegroundColor Cyan
        Write-Host "  Enterprise Customer 360 PowerShell Task Runner" -ForegroundColor Cyan
        Write-Host "==========================================================" -ForegroundColor Cyan
        Write-Host "  .\run.ps1 setup        - Install Python dependencies"
        Write-Host "  .\run.ps1 generate     - Generate synthetic banking datasets"
        Write-Host "  .\run.ps1 test         - Run unit & integration tests"
        Write-Host "  .\run.ps1 producer     - Run Kafka producer simulator"
        Write-Host "  .\run.ps1 consumer     - Run Kafka consumer & fraud check"
        Write-Host "  .\run.ps1 tf-validate  - Validate Terraform templates"
        Write-Host "  .\run.ps1 sync         - Sync Glue PySpark scripts to S3"
        Write-Host "==========================================================" -ForegroundColor Cyan
    }
}
