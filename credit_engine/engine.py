"""Core credit engine logic."""

from typing import Tuple
from credit_engine.models import Application, Decision
from credit_engine.rules import check_pre_screening_rules


# Tax brackets
TAX_BRACKETS = [
    (350000, 0.10),
    (400000, 0.15),
    (600000, 0.20),
    (750000, 0.25),
    (float("inf"), 0.30),
]

# Child support cost - estimated monthly cost per child
MONTHLY_CHILD_COST = 3000  # Reasonable estimate for child-related expenses

# Interest rate brackets by credit score
INTEREST_RATE_BRACKETS = [
    (150, 0.1599),
    (300, 0.1499),
    (450, 0.1399),
    (600, 0.1299),
    (float("inf"), 0.1199),
]

# Duration brackets by loan amount
DURATION_BRACKETS = [
    (50000, 5),
    (100000, 8),
    (float("inf"), 10),
]


def calculate_tax_rate(gross_income_annual: int) -> float:
    """Calculate tax rate based on income brackets."""
    for threshold, rate in TAX_BRACKETS:
        if gross_income_annual < threshold:
            return rate
    return TAX_BRACKETS[-1][1]
    # Should not reach here
    # but defensive and should defintiely get logged or raise as an error


def calculate_interest_rate(credit_score: int) -> float:
    """Calculate interest rate based on credit score."""
    for threshold, rate in INTEREST_RATE_BRACKETS:
        if credit_score < threshold:
            return rate
    return INTEREST_RATE_BRACKETS[-1][1]
    # Should not reach here,
    # but defensive and should defintiely get logged or raise as an error


def calculate_max_duration(loan_amount: float) -> int:
    """Calculate maximum duration based on loan amount."""
    for threshold, duration in DURATION_BRACKETS:
        if loan_amount < threshold:
            return duration
    return DURATION_BRACKETS[-1][1]
    # Should not reach here
    # but defensive and should defintiely get logged or raise as an error


def calculate_monthly_disposable_amount(application: Application) -> float:
    """Calculate monthly disposable amount including child support costs."""
    monthly_gross = application.gross_income_annual / 12
    tax_rate = calculate_tax_rate(application.gross_income_annual)
    monthly_tax = monthly_gross * tax_rate

    # Calculate child support costs
    monthly_child_costs = application.number_of_children * MONTHLY_CHILD_COST

    disposable = (
        monthly_gross
        - monthly_tax
        - application.transportation_cost_monthly
        - application.housing_cost_monthly
        - application.debt_cost_monthly
        - monthly_child_costs
    )

    return max(
        0.0, disposable
    )  # Cannot be negative and should defintiely get logged or raise as an error


def calculate_loan_amount(
    monthly_payment: float, annual_interest_rate: float, duration_years: int
) -> float:
    """Calculate loan amount using annuity formula."""
    if monthly_payment <= 0:
        return 0.0

    monthly_rate = annual_interest_rate / 12
    num_payments = duration_years * 12

    if monthly_rate == 0:
        return monthly_payment * num_payments

    # P = PMT × (1 - (1 + r)^(-n)) / r
    return monthly_payment * (1 - (1 + monthly_rate) ** (-num_payments)) / monthly_rate


def find_optimal_loan_amount(monthly_disposable: float, credit_score: int) -> Tuple[float, int]:
    """Find the optimal loan amount and duration to maximize loan value."""
    if monthly_disposable <= 0:
        return 0.0, 5

    interest_rate = calculate_interest_rate(credit_score)
    best_amount = 0.0
    best_duration = 5

    # Try different durations to find the optimal one
    for max_amount, duration in DURATION_BRACKETS:
        loan_amount = calculate_loan_amount(monthly_disposable, interest_rate, duration)

        # Check if this duration is applicable for this loan amount
        actual_duration = calculate_max_duration(loan_amount)
        if actual_duration >= duration:
            if loan_amount > best_amount:
                best_amount = loan_amount
                best_duration = duration

    return best_amount, best_duration


def evaluate(application: Application) -> Decision:
    """Evaluate a credit application and return a decision."""
    # Check pre-screening rules
    rejection_reason = check_pre_screening_rules(application)

    if rejection_reason:
        return Decision(
            application_id=application.application_id,
            is_approved=False,
            max_loan_amount=0.0,
            rejection_reason=rejection_reason,
            monthly_disposable_amount=None,
            interest_rate=None,
            max_duration_years=None,
        )

    # Calculate disposable amount
    monthly_disposable = calculate_monthly_disposable_amount(application)

    if monthly_disposable <= 0:
        return Decision(
            application_id=application.application_id,
            is_approved=False,
            max_loan_amount=0.0,
            rejection_reason="Insufficient disposable income",
            monthly_disposable_amount=monthly_disposable,
            interest_rate=None,
            max_duration_years=None,
        )

    # Calculate optimal loan amount and duration
    max_loan_amount, max_duration_years = find_optimal_loan_amount(
        monthly_disposable, application.credit_score
    )

    if max_loan_amount <= 0:
        return Decision(
            application_id=application.application_id,
            is_approved=False,
            max_loan_amount=0.0,
            rejection_reason="Calculated loan amount too low",
            monthly_disposable_amount=monthly_disposable,
            interest_rate=None,
            max_duration_years=None,
        )

    interest_rate = calculate_interest_rate(application.credit_score)

    return Decision(
        application_id=application.application_id,
        is_approved=True,
        max_loan_amount=round(max_loan_amount, 2),
        rejection_reason=None,
        monthly_disposable_amount=round(monthly_disposable, 2),
        interest_rate=interest_rate,
        max_duration_years=max_duration_years,
    )
