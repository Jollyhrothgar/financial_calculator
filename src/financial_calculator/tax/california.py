"""California state tax calculations."""

from typing import Literal

from financial_calculator.tax.brackets import (
    FilingStatus,
    CaliforniaTaxBrackets,
    get_california_brackets,
)


def calculate_ordinary_income_tax(
    taxable_income: float,
    filing_status: FilingStatus,
    tax_year: int,
) -> float:
    """Calculate California ordinary income tax liability.

    Note: California taxes capital gains as ordinary income, so this function
    is used for both ordinary income and capital gains.

    Args:
        taxable_income: The total taxable income (ordinary + capital gains)
        filing_status: The tax filing status
        tax_year: The tax year

    Returns:
        California ordinary income tax due

    Raises:
        ValueError: If brackets are not available or filing status is invalid
    """
    if taxable_income < 0:
        return 0.0

    brackets = get_california_brackets(tax_year)
    california_brackets = brackets["ordinary_income"].get(filing_status)

    if not california_brackets:
        raise ValueError(f"Invalid filing status: {filing_status} for California ordinary income.")

    tax_due = 0.0
    remaining_income = taxable_income

    for bracket in california_brackets:
        if remaining_income <= 0:
            break

        min_income = bracket["min_income"]
        max_income = bracket["max_income"]
        rate = bracket["rate"]

        if taxable_income > min_income:
            taxable_in_bracket = min(remaining_income, max_income - min_income)
            tax_due += taxable_in_bracket * rate
            remaining_income -= taxable_in_bracket

    return tax_due


def calculate_capital_gains_tax(
    taxable_capital_gain: float,
    ordinary_income: float,
    filing_status: FilingStatus,
    tax_year: int,
) -> float:
    """Calculate California capital gains tax liability.

    Note: California taxes capital gains as ordinary income, so this calculates
    the marginal tax on capital gains by comparing tax on combined income
    vs. tax on ordinary income alone.

    Args:
        taxable_capital_gain: The total capital gain to be taxed
        ordinary_income: The individual's ordinary taxable income
        filing_status: The tax filing status
        tax_year: The tax year

    Returns:
        California capital gains tax due
    """
    if taxable_capital_gain <= 0:
        return 0.0

    # California capital gains are taxed as ordinary income
    # Calculate tax on combined income, then subtract tax on just ordinary income
    combined_taxable_income = ordinary_income + taxable_capital_gain

    # Use the california calculate_ordinary_income_tax function (defined above)
    tax_before_cg = calculate_ordinary_income_tax(ordinary_income, filing_status, tax_year)
    tax_after_cg = calculate_ordinary_income_tax(combined_taxable_income, filing_status, tax_year)

    return tax_after_cg - tax_before_cg
