"""Tests for FastAPI application."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint():
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_decision_endpoint_approved():
    """Test decision endpoint with approved application."""
    application_data = {
        "application_id": 12345,
        "product_type": "car_loan",
        "age": 30,
        "gross_income_annual": 500000,
        "total_sum_debt": 200000,
        "housing_cost_monthly": 8000,
        "debt_cost_monthly": 3000,
        "transportation_cost_monthly": 500,
        "number_of_children": 1,
        "credit_score": 400,
        "has_payment_remarks": False,
    }

    response = client.post("/decision", json=application_data)
    assert response.status_code == 200

    decision = response.json()
    assert decision["application_id"] == 12345
    assert decision["is_approved"] is True
    assert decision["max_loan_amount"] > 0
    assert decision["rejection_reason"] is None
    assert decision["monthly_disposable_amount"] > 0
    assert decision["interest_rate"] == 0.1399
    assert decision["max_duration_years"] in [5, 8, 10]


def test_decision_endpoint_rejected():
    """Test decision endpoint with rejected application."""
    application_data = {
        "application_id": 12346,
        "product_type": "car_loan",
        "age": 20,  # Too young
        "gross_income_annual": 500000,
        "total_sum_debt": 200000,
        "housing_cost_monthly": 8000,
        "debt_cost_monthly": 3000,
        "transportation_cost_monthly": 500,
        "number_of_children": 1,
        "credit_score": 400,
        "has_payment_remarks": False,
    }

    response = client.post("/decision", json=application_data)
    assert response.status_code == 200

    decision = response.json()
    assert decision["application_id"] == 12346
    assert decision["is_approved"] is False
    assert decision["max_loan_amount"] == 0.0
    assert decision["rejection_reason"] == "Age below minimum requirement"
    assert decision["monthly_disposable_amount"] is None
    assert decision["interest_rate"] is None
    assert decision["max_duration_years"] is None


def test_decision_endpoint_invalid_data():
    """Test decision endpoint with invalid data."""
    invalid_data = {
        "application_id": "not_a_number",
        "product_type": "invalid_product",
        "age": -5,
    }

    response = client.post("/decision", json=invalid_data)
    assert response.status_code == 422  # Validation error


def test_batch_endpoint():
    """Test batch endpoint with multiple applications."""
    applications_data = [
        {
            "application_id": 1,
            "product_type": "car_loan",
            "age": 30,
            "gross_income_annual": 500000,
            "total_sum_debt": 200000,
            "housing_cost_monthly": 8000,
            "debt_cost_monthly": 3000,
            "transportation_cost_monthly": 500,
            "number_of_children": 1,
            "credit_score": 400,
            "has_payment_remarks": False,
        },
        {
            "application_id": 2,
            "product_type": "car_loan",
            "age": 20,  # This one should be rejected
            "gross_income_annual": 500000,
            "total_sum_debt": 200000,
            "housing_cost_monthly": 8000,
            "debt_cost_monthly": 3000,
            "transportation_cost_monthly": 500,
            "number_of_children": 1,
            "credit_score": 400,
            "has_payment_remarks": False,
        },
    ]

    response = client.post("/batch", json=applications_data)
    assert response.status_code == 200

    decisions = response.json()
    assert len(decisions) == 2

    # First application should be approved
    assert decisions[0]["application_id"] == 1
    assert decisions[0]["is_approved"] is True

    # Second application should be rejected
    assert decisions[1]["application_id"] == 2
    assert decisions[1]["is_approved"] is False
    assert decisions[1]["rejection_reason"] == "Age below minimum requirement"


def test_batch_endpoint_empty_list():
    """Test batch endpoint with empty list."""
    response = client.post("/batch", json=[])
    assert response.status_code == 200
    assert response.json() == []


def test_batch_endpoint_invalid_data():
    """Test batch endpoint with invalid data."""
    invalid_data = [{"invalid": "data"}]

    response = client.post("/batch", json=invalid_data)
    assert response.status_code == 422  # Validation error


def test_root_endpoint():
    """Test root endpoint returns HTML."""
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "Credit Engine" in response.text


def test_consumer_loan_decision():
    """Test decision endpoint with consumer loan."""
    application_data = {
        "application_id": 12347,
        "product_type": "consumer_loan",
        "age": 25,
        "gross_income_annual": 400000,
        "total_sum_debt": 300000,
        "housing_cost_monthly": 7000,
        "debt_cost_monthly": 4000,
        "transportation_cost_monthly": 600,
        "number_of_children": 0,
        "credit_score": 350,
        "has_payment_remarks": False,
    }

    response = client.post("/decision", json=application_data)
    assert response.status_code == 200

    decision = response.json()
    assert decision["application_id"] == 12347
    assert decision["is_approved"] is True
    assert decision["max_loan_amount"] > 0
    assert decision["rejection_reason"] is None
    assert decision["monthly_disposable_amount"] > 0
    assert decision["interest_rate"] == 0.1399
    assert decision["max_duration_years"] in [5, 8, 10]
