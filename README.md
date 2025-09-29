# Nobo credit engine exercise

## What i implemented

- Basic credit engine that evaluates applications
- FastAPI for REST requests
- Simple Web Interface running at :8000
- CLI interface to interact with the engine from the console
- Tests using pytest
- GitHub Action ci/cd

## How to get this running

#### clone the repo

```bash
# Clone the repository
git clone git@github.com:cf-lucas-moskau/nobo-credit-engine.git
cd nobo-credit-engine
```

### Prerequisites

- **Python 3.11+**
- **uv** (Python package manager) - [Install uv](https://docs.astral.sh/uv/getting-started/installation/)
- **make** (optional, for convenience commands)
- **Docker** (optional, for containerized deployment)

### run the app

```bash
# Daily development (no Docker)
# Option 1: Using make (convenience commands)
make dev          # Start local server
make test         # Run tests
make lint         # Check code quality
make cli-one      # Test single application
make cli-batch    # Test batch application

# Option 2: Using uv directly (if you don't have make)
uv pip install -e .[dev]  # Install dependencies first
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000  # Start server
uv run pytest -q --cov=credit_engine --cov-report=term-missing   # Run tests
uv run ruff check . && uv run black --check .                    # Check code quality
uv run python -m cli.main --file data/one_app.json               # Test single app
uv run python -m cli.main --batch data/many_apps.json            # Test batch apps

# Production deployment (with Docker, also works locally ofc)
docker build -t credit-engine .
mkdir -p docker_data
# Creating a docker_data folder to save requests log locally even in Docker environment
docker run --rm -p 8000:8000 -v $(pwd)/docker_data:/app/data credit-engine

# Open browser to:
# - http://localhost:8000 (UI)
# - http://localhost:8000/docs (API documentation)
```

## Project Structure

```
.
├── data/                    # Sample application data
│   ├── many_apps.json
│   └── one_app.json
├── credit_engine/           # Core engine package
│   ├── __init__.py
│   ├── models.py           # Pydantic models
│   ├── rules.py            # Pre-screening rules
│   ├── engine.py           # Core evaluation logic
│   └── io.py               # File I/O utilities
├── app/                     # FastAPI application
│   ├── main.py             # API endpoints
│   ├── templates/
│   │   └── index.html      # Web UI
│   └── static/
│       └── app.js          # Frontend JavaScript
├── cli/                     # Command line interface
│   ├── __init__.py
│   └── main.py
├── tests/                   # Test suite
│   ├── test_rules.py
│   ├── test_engine.py
│   ├── test_api.py
│   └── test_cli.py
├── pyproject.toml          # Project configuration
├── Makefile                # Development commands
├── Dockerfile              # Container configuration
└── README.md               # This file
```

### Decisions made along the way

- Keep business logic (credit engine) as modular as posible
- Assuming a global currency, which needs to be changed if multiple need to be supported
- Flat tax rates per bracket
- Maxiize loan amount when multiple duration options exist (guessing this is how banks do it)
- Noticed we have data on `number_of_children` but never used it, added 3,000 monthly cost per child to disposable income calculation

## Possible future scenarios

Question: How would you extend your solution to accommodate for more products or expanding to new countries?

-> Move product rules from rules.py to a plugin based system

```python
# Current: Hard-coded rules in rules.py
# Future: Plugin-based product system
@dataclass
class ProductConfig:
    name: str
    min_age: int
    min_income: Optional[int]
    max_dti: float
    min_credit_score: int
    allows_payment_remarks: bool

# Register new products dynamically
PRODUCTS = {
    "car_loan": ProductConfig("car_loan", 25, 200000, 1.5, 100, False),
    "mortgage": ProductConfig("mortgage", 21, 300000, 0.8, 200, False),
    "business_loan": ProductConfig("business_loan", 25, 500000, 2.0, 150, True),
}
```

Question: Could we put some of the parameters in configuration files? How would you do it?

-> Yeah, for sure

```yaml
# config/products/car_loan.yaml
name: "car_loan"
rules:
  min_age: 25
  min_income: 200000
  max_debt_to_income: 1.5
  min_credit_score: 100
  allow_payment_remarks: false
```

- Use `pydantic-settings` for environment-based config
- YAML/JSON files for business rules
- Database storage for dynamic rule updates
- Config validation with Pydantic models
- Hot-reloading for rule changes without deployment

Question: How would you make sure there is a clear audit trail for each credit decision?

-> Started doing this a little bit even in the example. Would implement dedicated logs with corresponding IDs, store them in audit tables and make them immutable. Maybe even make decisions replayable

```python
@dataclass
class AuditEntry:
    decision_id: str
    application_id: int
    timestamp: datetime
    decision: Decision
    rule_evaluations: List[RuleEvaluation]
    calculation_steps: List[CalculationStep]
    user_id: Optional[str]
    session_id: str
    ip_address: str
    user_agent: str

class RuleEvaluation:
    rule_name: str
    input_values: Dict[str, Any]
    result: bool
    reason: str
    execution_time_ms: float
```

**Example Audit Trail:**

```json
{
  "decision_id": "dec_2025_001",
  "application_id": 12345,
  "timestamp": "2025-09-29T10:30:00Z",
  "decision": { "is_approved": true, "max_loan_amount": 150000 },
  "rule_evaluations": [
    {
      "rule": "age_check",
      "input": { "age": 30, "product": "car_loan" },
      "result": true,
      "reason": "Age 30 >= minimum 25"
    }
  ],
  "calculation_steps": [
    {
      "step": "tax_calculation",
      "input_income": 400000,
      "tax_rate": 0.2,
      "monthly_tax": 6666.67
    }
  ]
}
```
