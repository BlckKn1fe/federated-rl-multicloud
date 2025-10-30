.PHONY: setup lint test run-demo plots docker-build

setup:
	python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt

lint:
	python -m pyflakes src || true

test:
	pytest -q

run-demo:
	python -m src.run_experiment --config configs/experiments/small_demo.yaml

plots:
	python -m src.tools.plot_results --input results/small_demo/metrics.csv --out results/small_demo/plots

docker-build:
	docker build -t frl-multicloud:latest .
