# Makefile for Enterprise Customer 360 Data Platform (Apache Kafka Architecture)

.PHONY: help setup generate-data kafka-producer kafka-consumer test tf-init tf-plan clean

help:
	@echo "Available Makefile Commands:"
	@echo "  make setup          - Install Python dependencies for Kafka & testing"
	@echo "  make generate-data  - Generate synthetic banking datasets"
	@echo "  make kafka-producer - Run Python Kafka event producer simulator"
	@echo "  make kafka-consumer - Run Python Kafka consumer & fraud processor"
	@echo "  make test           - Run unit and integration tests"
	@echo "  make tf-init        - Initialize Terraform working directory"
	@echo "  make tf-plan        - Generate Terraform execution plan"
	@echo "  make clean          - Clean bytecode and cached files"

setup:
	python -m pip install --upgrade pip
	pip install kafka-python pytest boto3 pandas pyarrow

generate-data:
	python sample_data/generate_sample_data.py

kafka-producer:
	python kafka/kafka_producer.py

kafka-consumer:
	python kafka/kafka_consumer.py

test:
	python -m unittest discover -s tests/unit -p "test_*.py"
	python -m unittest discover -s tests/integration -p "test_*.py"

tf-init:
	cd infra/terraform && terraform init

tf-plan:
	cd infra/terraform && terraform plan

clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	rm -rf .pytest_cache
