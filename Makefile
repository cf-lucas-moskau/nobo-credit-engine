PY=uv run
UV=uv

.PHONY: install fmt lint type test dev cli-one cli-batch

install:
	$(UV) venv
	$(UV) pip install -e .[dev]

fmt:
	$(PY) black .
	$(PY) ruff check --fix .

lint:
	$(PY) ruff check .
	$(PY) black --check .

type:
	$(PY) mypy .

test:
	$(PY) pytest -q --cov=credit_engine --cov-report=term-missing

dev:
	$(PY) uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

cli-one:
	$(PY) python -m cli.main --file data/one_app.json

cli-batch:
	$(PY) python -m cli.main --batch data/many_apps.json
