.PHONY: install test lint generate samples audit demo clean

install:
	python3 -m pip install -e ".[dev]"

install-demo:
	python3 -m pip install -e ".[dev,demo]"

test:
	pytest -q

lint:
	ruff check src tests scripts

generate:
	python scripts/generate_dataset.py --rows 2000 --out data/train.jsonl --clean-out data/clean.jsonl

samples:
	python scripts/make_samples.py

audit:
	python -m payhaq.cli audit samples/pf_error_payslip.json

demo:
	python -m payhaq.demo.app

clean:
	rm -rf .pytest_cache .ruff_cache __pycache__ src/payhaq/__pycache__ src/payhaq/*/__pycache__
