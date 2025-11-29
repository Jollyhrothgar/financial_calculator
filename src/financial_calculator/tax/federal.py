"""Federal tax calculations."""

from typing import Literal

from financial_calculator.tax.brackets import (
    FilingStatus,
    FederalTaxBrackets,
    get_federal_brackets,
)


def calculate_ordinary_income_tax(
    taxable_income: float,
    filing_status: FilingStatus,
    tax_year: int,
) -> float:
    """Calculate federal ordinary income tax liability.

    Args:
        taxable_income: The total ordinary taxable income
        filing_status: The tax filing status
        tax_year: The tax year

    Returns:
        Federal ordinary income tax due

    Raises:
        ValueError: If brackets are not available or filing status is invalid
    """
    if taxable_income < 0:
        return 0.0

    brackets = get_federal_brackets(tax_year)
    federal_brackets = brackets["ordinary_income"].get(filing_status)

    if not federal_brackets:
        raise ValueError(f"Invalid filing status: {filing_status} for federal ordinary income.")

    tax_due = 0.0
    remaining_income = taxable_income

    for bracket in federal_brackets:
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
    is_long_term: bool,
) -> float:
    """Calculate federal capital gains tax liability.

    Args:
        taxable_capital_gain: The total capital gain to be taxed
        ordinary_income: The individual's ordinary taxable income
            (used for federal LTCG bracket placement)
        filing_status: The tax filing status
        tax_year: The tax year
        is_long_term: True if long-term capital gain, False for short-term

    Returns:
        Federal capital gains tax due

    Raises:
        ValueError: If brackets are not available or filing status is invalid
    """
    if taxable_capital_gain <= 0:
        return 0.0

    if not is_long_term:
        # Short-term capital gains are taxed as ordinary income
        combined_income = ordinary_income + taxable_capital_gain
        tax_before = calculate_ordinary_income_tax(ordinary_income, filing_status, tax_year)
        tax_after = calculate_ordinary_income_tax(combined_income, filing_status, tax_year)
        return tax_after - tax_before

    # Long-term capital gains calculation
    brackets = get_federal_brackets(tax_year)
    ltcg_brackets = brackets["long_term_capital_gains"].get(filing_status)

    if not ltcg_brackets:
        raise ValueError(
            f"Invalid filing status: {filing_status} for federal long-term capital gains."
        )

    # Federal LTCG calculation: ordinary income pushes capital gains into higher brackets
    income_for_ltcg_calculation = ordinary_income
    remaining_capital_gain = taxable_capital_gain
    capital_gains_tax = 0.0

    for bracket in ltcg_brackets:
        if remaining_capital_gain <= 0:
            break

        min_income = bracket["min_income"]
        max_income = bracket["max_income"]
        rate = bracket["rate"]

        # If ordinary income has not filled up this bracket
        if income_for_ltcg_calculation < max_income:
            # The part of the capital gain that falls into this bracket
            bracket_space = max_income - max(min_income, income_for_ltcg_calculation)
            taxable_in_current_bracket = min(remaining_capital_gain, bracket_space)
            capital_gains_tax += taxable_in_current_bracket * rate
            remaining_capital_gain -= taxable_in_current_bracket

        # Move ordinary income past current bracket for subsequent capital gains calculations
        income_for_ltcg_calculation = max(income_for_ltcg_calculation, max_income)

    return capital_gains_tax
