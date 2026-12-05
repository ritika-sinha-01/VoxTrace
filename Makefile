.PHONY: run test benchmark
run:
	python -m src.main --input data/sample_calls.json

test:
	python -m pytest -q

benchmark:
	python -m benchmarks.benchmark
