"""Standard deduction and other deduction calculations."""

from typing import Literal

from financial_calculator.scenarios.models import FilingStatus


# Standard deduction amounts by year and filing status
STANDARD_DEDUCTIONS: dict[int, dict[FilingStatus, float]] = {
    2023: {
        "Single": 13850.0,
        "MarriedFilingJointly": 27700.0,
        "HeadOfHousehold": 20800.0,
    },
    2025: {
        # 2025 standard deductions (estimated with inflation)
        "Single": 16100.0,  # Approximate
        "MarriedFilingJointly": 32200.0,  # Approximate
        "HeadOfHousehold": 24150.0,  # Approximate
    },
}


def get_standard_deduction(
    filing_status: FilingStatus,
    tax_year: int,
) -> float:
    """Get standard deduction for a given filing status and tax year.

    Args:
        filing_status: Tax filing status
        tax_year: Tax year

    Returns:
        Standard deduction amount

    Raises:
        ValueError: If standard deduction not available for the year
    """
    if tax_year not in STANDARD_DEDUCTIONS:
        raise ValueError(f"Standard deduction for year {tax_year} is not available.")

    deductions = STANDARD_DEDUCTIONS[tax_year]
    if filing_status not in deductions:
        raise ValueError(f"Standard deduction for filing status {filing_status} is not available.")

    return deductions[filing_status]


def calculate_amt_addback(
    standard_deduction_used: float,
    salt_deduction_used: float,
) -> float:
    """Calculate add-back amount for AMT calculations.

    For AMT purposes, the standard deduction and SALT deduction
    are added back to taxable income.

    Args:
        standard_deduction_used: Standard deduction used for regular tax
        salt_deduction_used: SALT deduction used for regular tax

    Returns:
        Total amount to add back for AMT calculations
    """
    return standard_deduction_used + salt_deduction_used
