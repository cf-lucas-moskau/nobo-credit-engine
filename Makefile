PY=uv run
UV=uv

.PHONY: install fmt lint type test dev cli-one cli-batch

install:
	$(UV) venv
	$(UV) pip install -e .[dev]

fmt:
	$(UV) pip install -e .[dev]
	$(PY) black .
	$(PY) ruff check --fix .

lint:
	$(UV) pip install -e .[dev]
	$(PY) ruff check .
	$(PY) black --check .

type:
	$(UV) pip install -e .[dev]
	$(PY) mypy .

test:
	$(UV) pip install -e .[dev]
	$(PY) pytest -q --cov=credit_engine --cov-report=term-missing

dev:
	$(UV) pip install -e .[dev]
	$(PY) uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

cli-one:
	$(UV) pip install -e .[dev]
	$(PY) python -m cli.main --file data/one_app.json

cli-batch:
	$(UV) pip install -e .[dev]
	$(PY) python -m cli.main --batch data/many_apps.json
