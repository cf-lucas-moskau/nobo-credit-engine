"""Pre-screening rules for credit applications."""

from typing import Optional
from credit_engine.models import Application


# Business rule constants
MIN_AGE_CAR_LOAN = 25
MIN_AGE_CONSUMER_LOAN = 20
MIN_INCOME_CAR_LOAN = 200000
MAX_DTI_CAR_LOAN = 1.5
MAX_DTI_CONSUMER_LOAN = 1.7
MIN_CREDIT_SCORE_CAR_LOAN = 100
MIN_CREDIT_SCORE_CONSUMER_LOAN = 150


def calculate_debt_to_income_ratio(application: Application) -> float:
    """Calculate debt to income ratio."""
    if application.gross_income_annual == 0:
        return float("inf")
    return application.total_sum_debt / application.gross_income_annual


def check_car_loan_rules(application: Application) -> Optional[str]:
    """Check pre-screening rules for car loans."""
    if application.age < MIN_AGE_CAR_LOAN:
        return "Age below minimum requirement"

    if application.gross_income_annual < MIN_INCOME_CAR_LOAN:
        return "Annual gross income below minimum requirement"

    dti_ratio = calculate_debt_to_income_ratio(application)
    if dti_ratio > MAX_DTI_CAR_LOAN:
        return "Debt to income ratio exceeds maximum allowed"

    if application.has_payment_remarks:
        return "Applicant has payment remarks"

    if application.credit_score < MIN_CREDIT_SCORE_CAR_LOAN:
        return "Credit score below minimum requirement"

    return None


def check_consumer_loan_rules(application: Application) -> Optional[str]:
    """Check pre-screening rules for consumer loans."""
    if application.age < MIN_AGE_CONSUMER_LOAN:
        return "Age below minimum requirement"

    dti_ratio = calculate_debt_to_income_ratio(application)
    if dti_ratio > MAX_DTI_CONSUMER_LOAN:
        return "Debt to income ratio exceeds maximum allowed"

    if application.has_payment_remarks:
        return "Applicant has payment remarks"

    if application.credit_score < MIN_CREDIT_SCORE_CONSUMER_LOAN:
        return "Credit score below minimum requirement"

    return None


def check_pre_screening_rules(application: Application) -> Optional[str]:
    """Check all pre-screening rules based on product type."""
    if application.product_type == "car_loan":
        return check_car_loan_rules(application)
    elif application.product_type == "consumer_loan":
        return check_consumer_loan_rules(application)
    else:
        return f"Unsupported product type: {application.product_type}"
