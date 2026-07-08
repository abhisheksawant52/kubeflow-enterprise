.DEFAULT_GOAL := help
.PHONY: help install lint format test build clean compile helm-lint kustomize-build

install: ## Install package with dev dependencies
	python -m pip install --upgrade pip
	pip install -e ".[dev]"

lint: ## Run ruff and black in check mode
	ruff check src tests
	black --check src tests

format: ## Auto-format the codebase
	ruff check --fix src tests
	black src tests

test: ## Run the test suite
	pytest

build: ## Build distribution artifacts
	python -m pip install --upgrade build
	python -m build

compile: ## Compile the example pipeline to an IR package
	kfpctl compile --output training_pipeline.yaml

helm-lint: ## Lint the Helm chart
	helm lint helm/kubeflow-pipelines

kustomize-build: ## Render the dev and prod kustomize overlays
	kubectl kustomize manifests/overlays/dev
	kubectl kustomize manifests/overlays/prod

clean: ## Remove build and cache artifacts
	rm -rf build dist *.egg-info src/*.egg-info .pytest_cache .ruff_cache
	find . -type d -name __pycache__ -prune -exec rm -rf {} +

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-16s\033[0m %s\n", $$1, $$2}'
