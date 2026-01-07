.PHONY: install test refinery audit api clean

install:
	pip install -r requirements.txt

test:
	pytest tests/unit

refinery:
	python scripts/spark_processor.py

audit:
	python scripts/generate_final_report.py

api:
	uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	rm -rf mlruns/
	rm -rf data/raw/*.parquet