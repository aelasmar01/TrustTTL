.PHONY: lint typecheck test build ci

PYTHON ?= python3

lint:
	$(PYTHON) -m ruff check apps/api
	npm run lint

typecheck:
	$(PYTHON) -m mypy apps/api/trustttl
	npm run typecheck

test:
	$(PYTHON) -m pytest apps/api/tests

build:
	$(PYTHON) -m compileall -q apps/api/trustttl
	npm run build

ci: lint typecheck test build

