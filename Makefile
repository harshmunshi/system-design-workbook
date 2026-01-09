.PHONY: help install install-uv install-dev docs serve clean test format lint

help:
	@echo "System Design Workbook - Makefile Commands"
	@echo ""
	@echo "  make install-uv    - Install with uv (recommended, fast!)"
	@echo "  make install       - Install with pip"
	@echo "  make install-dev   - Install dev dependencies"
	@echo "  make docs          - Build documentation"
	@echo "  make serve         - Serve documentation locally"
	@echo "  make clean         - Clean build artifacts"
	@echo "  make test          - Run tests"
	@echo "  make format        - Format code"
	@echo "  make lint          - Lint code"
	@echo ""

install-uv:
	@echo "Installing with uv (fast!)..."
	@command -v uv >/dev/null 2>&1 || { echo "Installing uv..."; curl -LsSf https://astral.sh/uv/install.sh | sh; }
	uv venv --python 3.9
	@echo "Activating virtual environment..."
	@echo "Run: source .venv/bin/activate (or .venv\\Scripts\\activate on Windows)"
	uv pip install -e ".[docs,dev]"

install:
	pip install -r requirements.txt

install-dev:
	pip install -e ".[dev,docs]"

docs:
	mkdocs build

serve:
	mkdocs serve

clean:
	rm -rf site/
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*.db" -delete

test:
	pytest tests/ -v

test-coverage:
	pytest tests/ --cov=exercises --cov=solutions --cov-report=html
	@echo "Coverage report generated in htmlcov/index.html"

format:
	black exercises/ solutions/ tests/
	isort exercises/ solutions/ tests/

lint:
	flake8 exercises/ solutions/ tests/
	mypy exercises/ solutions/ tests/

module1:
	@echo "Running Module 1 exercises..."
	python -m exercises.module1.exercise1
	python -m exercises.module1.exercise2

module2:
	@echo "Running Module 2 exercises..."
	python -m exercises.module2.exercise1
	python -m exercises.module2.exercise2

module3:
	@echo "Running Module 3 exercises..."
	python -m exercises.module3.exercise1

module4:
	@echo "Running Module 4 exercises..."
	python -m exercises.module4.exercise1

module5:
	@echo "Running Module 5 exercises..."
	python -m exercises.module5.exercise1

