"""Tests for edge cases and defensive code paths in the engine."""

from credit_engine.models import Application
from credit_engine.engine import (
    calculate_tax_rate,
    calculate_interest_rate,
    calculate_max_duration,
    evaluate,
)


def test_tax_rate_edge_case_max_income() -> None:
    """Test tax rate calculation for income above highest bracket."""
    # Test income way above 750k to hit the defensive fallback
    result = calculate_tax_rate(2000000)  # 2M income
    assert result == 0.30  # Should return highest tax rate


def test_interest_rate_edge_case_max_score() -> None:
    """Test interest rate for credit score above highest bracket."""
    # Test credit score way above 600 to hit the defensive fallback
    result = calculate_interest_rate(1000)  # Perfect credit score
    assert result == 0.1199  # Should return lowest interest rate


def test_max_duration_edge_case_huge_loan() -> None:
    """Test duration calculation for loan above highest bracket."""
    # Test loan amount way above 100k to hit the defensive fallback
    result = calculate_max_duration(5000000)  # 5M loan
    assert result == 10  # Should return longest duration


def test_evaluate_zero_loan_amount() -> None:
    """Test evaluation when calculated loan amount is zero or negative."""
    # Create application that will pass pre-screening but have zero disposable income
    app = Application(
        application_id=999,
        product_type="car_loan",
        age=30,
        gross_income_annual=250000,  # Above minimum for car loan (200k)
        total_sum_debt=50000,
        housing_cost_monthly=50000,  # Extremely high housing cost
        debt_cost_monthly=10000,  # High debt cost
        transportation_cost_monthly=5000,  # High transport cost
        number_of_children=5,
        credit_score=400,
        has_payment_remarks=False,
    )

    decision = evaluate(app)

    assert decision.application_id == 999
    assert decision.is_approved is False
    assert decision.max_loan_amount == 0.0
    assert decision.rejection_reason == "Insufficient disposable income"
    assert decision.monthly_disposable_amount == 0.0
