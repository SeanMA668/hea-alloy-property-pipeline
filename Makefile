# Common tasks. Run `make help`.
PY ?= python

.PHONY: help install dev test cov lint format reports check-reports docs docker

help:
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-14s %s\n", $$1, $$2}'

install: ## Pinned dependencies + the hea command
	$(PY) -m pip install -r requirements.txt
	$(PY) -m pip install --no-deps -e .

dev: install ## Plus test, lint and docs tools
	$(PY) -m pip install pytest-cov ruff mkdocs-material

test: ## Run the test suite
	$(PY) -m pytest -q

cov: ## Tests with coverage
	$(PY) -m pytest -q --cov --cov-report=term-missing:skip-covered

lint: ## Ruff lint (and format check of the formatted modules)
	ruff check pipeline tests
	ruff format --check pipeline/api.py pipeline/cli.py tests/test_api.py tests/test_proposal_scripts.py

reports: ## Rebuild every report that needs only committed data (no Thermo-Calc / MACE / API key)
	$(PY) -m pipeline.cli reports

check-reports: reports ## Rebuild reports, then fail if any Markdown report changed
	git diff --exit-code -- reports/*.md

docs: ## Build the documentation site into build/docs
	mkdocs build

docker: ## Build the pinned Docker image
	docker build -t hea-design .
