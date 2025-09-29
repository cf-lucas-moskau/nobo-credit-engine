"""Tests for credit engine core logic."""

from credit_engine.models import Application
from credit_engine.engine import (
    calculate_tax_rate,
    calculate_interest_rate,
    calculate_max_duration,
    calculate_monthly_disposable_amount,
    calculate_loan_amount,
    find_optimal_loan_amount,
    evaluate,
)


def test_calculate_tax_rate():
    """Test tax rate calculation for different income brackets."""
    assert calculate_tax_rate(300000) == 0.10
    assert calculate_tax_rate(350000) == 0.15
    assert calculate_tax_rate(380000) == 0.15
    assert calculate_tax_rate(400000) == 0.20
    assert calculate_tax_rate(500000) == 0.20
    assert calculate_tax_rate(600000) == 0.25
    assert calculate_tax_rate(700000) == 0.25
    assert calculate_tax_rate(750000) == 0.30
    assert calculate_tax_rate(1000000) == 0.30


def test_calculate_interest_rate():
    """Test interest rate calculation for different credit scores."""
    assert calculate_interest_rate(100) == 0.1599
    assert calculate_interest_rate(150) == 0.1499
    assert calculate_interest_rate(250) == 0.1499
    assert calculate_interest_rate(300) == 0.1399
    assert calculate_interest_rate(400) == 0.1399
    assert calculate_interest_rate(450) == 0.1299
    assert calculate_interest_rate(550) == 0.1299
    assert calculate_interest_rate(600) == 0.1199
    assert calculate_interest_rate(800) == 0.1199


def test_calculate_max_duration():
    """Test maximum duration calculation for different loan amounts."""
    assert calculate_max_duration(30000) == 5
    assert calculate_max_duration(50000) == 8
    assert calculate_max_duration(80000) == 8
    assert calculate_max_duration(100000) == 10
    assert calculate_max_duration(200000) == 10


def test_calculate_monthly_disposable_amount():
    """Test monthly disposable amount calculation."""
    app = Application(
        application_id=1,
        product_type="car_loan",
        age=30,
        gross_income_annual=400000,  # 33333/month, 20% tax = 6667, net = 26667
        total_sum_debt=200000,
        housing_cost_monthly=8000,
        debt_cost_monthly=3000,
        transportation_cost_monthly=500,
        number_of_children=1,
        credit_score=400,
        has_payment_remarks=False,
    )

    # 33333.33 - 6666.67 (tax) - 500 - 8000 - 3000 - 3000 (1 child) = 12166.66
    expected = 33333.33 - 6666.67 - 500 - 8000 - 3000 - 3000
    actual = calculate_monthly_disposable_amount(app)
    assert abs(actual - expected) < 1  # Allow small rounding difference


def test_calculate_monthly_disposable_amount_negative():
    """Test monthly disposable amount when expenses exceed income."""
    app = Application(
        application_id=1,
        product_type="car_loan",
        age=30,
        gross_income_annual=200000,  # Low income
        total_sum_debt=100000,
        housing_cost_monthly=20000,  # High expenses
        debt_cost_monthly=10000,
        transportation_cost_monthly=5000,
        number_of_children=1,
        credit_score=400,
        has_payment_remarks=False,
    )

    # Should return 0 even if calculation would be negative
    assert calculate_monthly_disposable_amount(app) == 0.0


def test_calculate_loan_amount():
    """Test loan amount calculation using annuity formula."""
    # Test with known values
    monthly_payment = 5000
    annual_rate = 0.12  # 1% monthly
    duration_years = 5

    # P = PMT × (1 - (1 + r)^(-n)) / r
    # P = 5000 × (1 - (1 + 0.01)^(-60)) / 0.01
    # P = 5000 × 44.955038
    expected = 224775.19  # Recalculated correctly
    actual = calculate_loan_amount(monthly_payment, annual_rate, duration_years)
    assert abs(actual - expected) < 1


def test_calculate_loan_amount_zero_payment():
    """Test loan amount with zero payment."""
    assert calculate_loan_amount(0, 0.12, 5) == 0.0


def test_calculate_loan_amount_zero_rate():
    """Test loan amount with zero interest rate."""
    monthly_payment = 1000
    duration_years = 5
    expected = monthly_payment * 12 * duration_years  # 60000
    actual = calculate_loan_amount(monthly_payment, 0, duration_years)
    assert actual == expected


def test_find_optimal_loan_amount():
    """Test finding optimal loan amount and duration."""
    monthly_disposable = 10000
    credit_score = 400  # 13.99% interest rate

    amount, duration = find_optimal_loan_amount(monthly_disposable, credit_score)

    # Should find the best combination
    assert amount > 0
    assert duration in [5, 8, 10]


def test_find_optimal_loan_amount_zero_disposable():
    """Test optimal loan amount with zero disposable income."""
    amount, duration = find_optimal_loan_amount(0, 400)
    assert amount == 0.0
    assert duration == 5


def test_evaluate_approved_application():
    """Test evaluation of an approved application."""
    app = Application(
        application_id=1,
        product_type="car_loan",
        age=30,
        gross_income_annual=500000,
        total_sum_debt=200000,
        housing_cost_monthly=8000,
        debt_cost_monthly=3000,
        transportation_cost_monthly=500,
        number_of_children=1,
        credit_score=400,
        has_payment_remarks=False,
    )

    decision = evaluate(app)

    assert decision.application_id == 1
    assert decision.is_approved is True
    assert decision.max_loan_amount > 0
    assert decision.rejection_reason is None
    assert decision.monthly_disposable_amount is not None and decision.monthly_disposable_amount > 0
    assert decision.interest_rate == 0.1399
    assert decision.max_duration_years in [5, 8, 10]


def test_evaluate_rejected_age():
    """Test evaluation of application rejected due to age."""
    app = Application(
        application_id=1,
        product_type="car_loan",
        age=20,  # Too young for car loan
        gross_income_annual=500000,
        total_sum_debt=200000,
        housing_cost_monthly=8000,
        debt_cost_monthly=3000,
        transportation_cost_monthly=500,
        number_of_children=1,
        credit_score=400,
        has_payment_remarks=False,
    )

    decision = evaluate(app)

    assert decision.application_id == 1
    assert decision.is_approved is False
    assert decision.max_loan_amount == 0.0
    assert decision.rejection_reason == "Age below minimum requirement"
    assert decision.monthly_disposable_amount is None
    assert decision.interest_rate is None
    assert decision.max_duration_years is None


def test_evaluate_rejected_disposable_income():
    """Test evaluation of application rejected due to insufficient disposable income."""
    app = Application(
        application_id=1,
        product_type="car_loan",
        age=30,
        gross_income_annual=250000,  # Low income
        total_sum_debt=100000,
        housing_cost_monthly=20000,  # High housing cost
        debt_cost_monthly=10000,  # High debt cost
        transportation_cost_monthly=2000,
        number_of_children=1,
        credit_score=400,
        has_payment_remarks=False,
    )

    decision = evaluate(app)

    assert decision.application_id == 1
    assert decision.is_approved is False
    assert decision.max_loan_amount == 0.0
    assert decision.rejection_reason == "Insufficient disposable income"
    assert decision.monthly_disposable_amount == 0.0
    assert decision.interest_rate is None
    assert decision.max_duration_years is None


def test_evaluate_consumer_loan():
    """Test evaluation of a consumer loan application."""
    app = Application(
        application_id=2,
        product_type="consumer_loan",
        age=25,
        gross_income_annual=400000,
        total_sum_debt=300000,
        housing_cost_monthly=7000,
        debt_cost_monthly=4000,
        transportation_cost_monthly=600,
        number_of_children=0,
        credit_score=350,
        has_payment_remarks=False,
    )

    decision = evaluate(app)

    assert decision.application_id == 2
    assert decision.is_approved is True
    assert decision.max_loan_amount > 0
    assert decision.rejection_reason is None
    assert decision.monthly_disposable_amount is not None and decision.monthly_disposable_amount > 0
    assert decision.interest_rate == 0.1399  # Credit score 350 -> 13.99%
    assert decision.max_duration_years in [5, 8, 10]


def test_calculate_monthly_disposable_amount_with_children() -> None:
    """Test monthly disposable amount calculation with children."""
    app = Application(
        application_id=1,
        product_type="car_loan",
        age=30,
        gross_income_annual=500000,  # 41,667/month
        total_sum_debt=50000,
        housing_cost_monthly=15000,
        debt_cost_monthly=3000,
        transportation_cost_monthly=2000,
        number_of_children=2,  # 2 children = 6,000/month in child costs
        credit_score=500,
        has_payment_remarks=False,
    )

    result = calculate_monthly_disposable_amount(app)
    # 41,667 - 8,333 (20% tax) - 15,000 - 3,000 - 2,000 - 6,000 (2 children) = 7,334
    assert abs(result - 7333.33) < 1


def test_evaluate_application_with_many_children() -> None:
    """Test that many children can lead to rejection due to insufficient disposable income."""
    app = Application(
        application_id=999,
        product_type="car_loan",
        age=35,
        gross_income_annual=300000,  # 25,000/month
        total_sum_debt=50000,
        housing_cost_monthly=10000,
        debt_cost_monthly=2000,
        transportation_cost_monthly=1000,
        number_of_children=5,  # 5 children = 15,000/month in child costs
        credit_score=500,
        has_payment_remarks=False,
    )

    decision = evaluate(app)

    # With 5 children, disposable income should be very low or negative
    # 25,000 - 3,750 (15% tax) - 10,000 - 2,000 - 1,000 - 15,000 = -6,750
    assert decision.is_approved is False
    assert decision.rejection_reason == "Insufficient disposable income"
