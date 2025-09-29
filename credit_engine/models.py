"""Pydantic models for credit engine."""

from typing import Literal, Optional
from pydantic import BaseModel, Field


class Application(BaseModel):
    """Credit application model."""

    application_id: int = Field(..., description="Unique application identifier")
    product_type: Literal["car_loan", "consumer_loan"] = Field(
        ..., description="Type of loan product"
    )
    age: int = Field(..., ge=18, le=100, description="Applicant age in years")
    gross_income_annual: int = Field(..., ge=0, description="Annual gross income in currency units")
    total_sum_debt: int = Field(..., ge=0, description="Total existing debt")
    housing_cost_monthly: int = Field(..., ge=0, description="Monthly housing costs")
    debt_cost_monthly: int = Field(..., ge=0, description="Monthly debt service costs")
    transportation_cost_monthly: int = Field(..., ge=0, description="Monthly transportation costs")
    number_of_children: int = Field(..., ge=0, description="Number of dependent children")
    credit_score: int = Field(..., ge=0, le=1000, description="Credit score")
    has_payment_remarks: bool = Field(..., description="Whether applicant has payment remarks")


class Decision(BaseModel):
    """Credit decision model."""

    application_id: int = Field(..., description="Application identifier")
    is_approved: bool = Field(..., description="Whether application is approved")
    max_loan_amount: float = Field(..., ge=0, description="Maximum loan amount offered")
    rejection_reason: Optional[str] = Field(None, description="Reason for rejection if declined")
    monthly_disposable_amount: Optional[float] = Field(
        None, description="Monthly disposable amount"
    )
    interest_rate: Optional[float] = Field(None, description="Interest rate offered")
    max_duration_years: Optional[int] = Field(None, description="Maximum loan duration in years")
