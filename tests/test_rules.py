"""Tests for credit engine rules."""

from credit_engine.models import Application
from credit_engine.rules import (
    calculate_debt_to_income_ratio,
    check_car_loan_rules,
    check_consumer_loan_rules,
    check_pre_screening_rules,
)


def test_debt_to_income_ratio():
    """Test debt to income ratio calculation."""
    app = Application(
        application_id=1,
        product_type="car_loan",
        age=30,
        gross_income_annual=400000,
        total_sum_debt=200000,
        housing_cost_monthly=8000,
        debt_cost_monthly=3000,
        transportation_cost_monthly=500,
        number_of_children=1,
        credit_score=400,
        has_payment_remarks=False,
    )

    assert calculate_debt_to_income_ratio(app) == 0.5


def test_debt_to_income_ratio_zero_income():
    """Test debt to income ratio with zero income."""
    app = Application(
        application_id=1,
        product_type="car_loan",
        age=30,
        gross_income_annual=0,
        total_sum_debt=200000,
        housing_cost_monthly=8000,
        debt_cost_monthly=3000,
        transportation_cost_monthly=500,
        number_of_children=1,
        credit_score=400,
        has_payment_remarks=False,
    )

    assert calculate_debt_to_income_ratio(app) == float("inf")


def test_car_loan_rules_pass():
    """Test car loan rules with valid application."""
    app = Application(
        application_id=1,
        product_type="car_loan",
        age=30,
        gross_income_annual=400000,
        total_sum_debt=200000,
        housing_cost_monthly=8000,
        debt_cost_monthly=3000,
        transportation_cost_monthly=500,
        number_of_children=1,
        credit_score=400,
        has_payment_remarks=False,
    )

    assert check_car_loan_rules(app) is None


def test_car_loan_rules_age_too_low():
    """Test car loan rules with age too low."""
    app = Application(
        application_id=1,
        product_type="car_loan",
        age=20,
        gross_income_annual=400000,
        total_sum_debt=200000,
        housing_cost_monthly=8000,
        debt_cost_monthly=3000,
        transportation_cost_monthly=500,
        number_of_children=1,
        credit_score=400,
        has_payment_remarks=False,
    )

    assert check_car_loan_rules(app) == "Age below minimum requirement"


def test_car_loan_rules_income_too_low():
    """Test car loan rules with income too low."""
    app = Application(
        application_id=1,
        product_type="car_loan",
        age=30,
        gross_income_annual=150000,
        total_sum_debt=50000,
        housing_cost_monthly=8000,
        debt_cost_monthly=3000,
        transportation_cost_monthly=500,
        number_of_children=1,
        credit_score=400,
        has_payment_remarks=False,
    )

    assert check_car_loan_rules(app) == "Annual gross income below minimum requirement"


def test_car_loan_rules_dti_too_high():
    """Test car loan rules with DTI too high."""
    app = Application(
        application_id=1,
        product_type="car_loan",
        age=30,
        gross_income_annual=400000,
        total_sum_debt=700000,  # DTI = 1.75 > 1.5
        housing_cost_monthly=8000,
        debt_cost_monthly=3000,
        transportation_cost_monthly=500,
        number_of_children=1,
        credit_score=400,
        has_payment_remarks=False,
    )

    assert check_car_loan_rules(app) == "Debt to income ratio exceeds maximum allowed"


def test_car_loan_rules_payment_remarks():
    """Test car loan rules with payment remarks."""
    app = Application(
        application_id=1,
        product_type="car_loan",
        age=30,
        gross_income_annual=400000,
        total_sum_debt=200000,
        housing_cost_monthly=8000,
        debt_cost_monthly=3000,
        transportation_cost_monthly=500,
        number_of_children=1,
        credit_score=400,
        has_payment_remarks=True,
    )

    assert check_car_loan_rules(app) == "Applicant has payment remarks"


def test_car_loan_rules_credit_score_too_low():
    """Test car loan rules with credit score too low."""
    app = Application(
        application_id=1,
        product_type="car_loan",
        age=30,
        gross_income_annual=400000,
        total_sum_debt=200000,
        housing_cost_monthly=8000,
        debt_cost_monthly=3000,
        transportation_cost_monthly=500,
        number_of_children=1,
        credit_score=50,
        has_payment_remarks=False,
    )

    assert check_car_loan_rules(app) == "Credit score below minimum requirement"


def test_consumer_loan_rules_pass():
    """Test consumer loan rules with valid application."""
    app = Application(
        application_id=1,
        product_type="consumer_loan",
        age=25,
        gross_income_annual=300000,
        total_sum_debt=200000,
        housing_cost_monthly=6000,
        debt_cost_monthly=2000,
        transportation_cost_monthly=400,
        number_of_children=0,
        credit_score=200,
        has_payment_remarks=False,
    )

    assert check_consumer_loan_rules(app) is None


def test_consumer_loan_rules_age_too_low():
    """Test consumer loan rules with age too low."""
    app = Application(
        application_id=1,
        product_type="consumer_loan",
        age=18,
        gross_income_annual=300000,
        total_sum_debt=200000,
        housing_cost_monthly=6000,
        debt_cost_monthly=2000,
        transportation_cost_monthly=400,
        number_of_children=0,
        credit_score=200,
        has_payment_remarks=False,
    )

    assert check_consumer_loan_rules(app) == "Age below minimum requirement"


def test_consumer_loan_rules_dti_too_high():
    """Test consumer loan rules with DTI too high."""
    app = Application(
        application_id=1,
        product_type="consumer_loan",
        age=25,
        gross_income_annual=300000,
        total_sum_debt=600000,  # DTI = 2.0 > 1.7
        housing_cost_monthly=6000,
        debt_cost_monthly=2000,
        transportation_cost_monthly=400,
        number_of_children=0,
        credit_score=200,
        has_payment_remarks=False,
    )

    assert check_consumer_loan_rules(app) == "Debt to income ratio exceeds maximum allowed"


def test_consumer_loan_rules_payment_remarks():
    """Test consumer loan rules with payment remarks."""
    app = Application(
        application_id=1,
        product_type="consumer_loan",
        age=25,
        gross_income_annual=300000,
        total_sum_debt=200000,
        housing_cost_monthly=6000,
        debt_cost_monthly=2000,
        transportation_cost_monthly=400,
        number_of_children=0,
        credit_score=200,
        has_payment_remarks=True,
    )

    assert check_consumer_loan_rules(app) == "Applicant has payment remarks"


def test_consumer_loan_rules_credit_score_too_low():
    """Test consumer loan rules with credit score too low."""
    app = Application(
        application_id=1,
        product_type="consumer_loan",
        age=25,
        gross_income_annual=300000,
        total_sum_debt=200000,
        housing_cost_monthly=6000,
        debt_cost_monthly=2000,
        transportation_cost_monthly=400,
        number_of_children=0,
        credit_score=100,
        has_payment_remarks=False,
    )

    assert check_consumer_loan_rules(app) == "Credit score below minimum requirement"


def test_check_pre_screening_rules_car_loan():
    """Test pre-screening rules dispatcher for car loan."""
    app = Application(
        application_id=1,
        product_type="car_loan",
        age=30,
        gross_income_annual=400000,
        total_sum_debt=200000,
        housing_cost_monthly=8000,
        debt_cost_monthly=3000,
        transportation_cost_monthly=500,
        number_of_children=1,
        credit_score=400,
        has_payment_remarks=False,
    )

    assert check_pre_screening_rules(app) is None


def test_check_pre_screening_rules_consumer_loan():
    """Test pre-screening rules dispatcher for consumer loan."""
    app = Application(
        application_id=1,
        product_type="consumer_loan",
        age=25,
        gross_income_annual=300000,
        total_sum_debt=200000,
        housing_cost_monthly=6000,
        debt_cost_monthly=2000,
        transportation_cost_monthly=400,
        number_of_children=0,
        credit_score=200,
        has_payment_remarks=False,
    )

    assert check_pre_screening_rules(app) is None
