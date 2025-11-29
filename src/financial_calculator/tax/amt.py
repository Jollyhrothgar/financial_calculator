"""Alternative Minimum Tax (AMT) calculations for federal and California."""

from typing import Literal

from financial_calculator.tax.brackets import (
    FilingStatus,
    get_federal_brackets,
    get_california_brackets,
)
from financial_calculator.tax.deductions import calculate_amt_addback


def calculate_federal_amt(
    regular_taxable_income: float,
    amt_preference_items: float,
    filing_status: FilingStatus,
    tax_year: int,
    standard_deduction_used: float = 0.0,
    salt_deduction_used: float = 0.0,
) -> float:
    """Calculate federal Alternative Minimum Tax (AMT).

    Args:
        regular_taxable_income: The individual's regular taxable income
        amt_preference_items: The total amount of AMT preference items
            (e.g., ISO bargain element)
        filing_status: The tax filing status
        tax_year: The tax year
        standard_deduction_used: Standard deduction used for regular tax (added back for AMT)
        salt_deduction_used: SALT deduction used for regular tax (added back for AMT)

    Returns:
        Federal AMT liability (tentative minimum tax)

    Raises:
        ValueError: If brackets are not available or filing status is invalid
    """
    brackets = get_federal_brackets(tax_year)
    amt_data = brackets["amt"]

    exemption = amt_data["exemption"].get(filing_status)
    phase_out_threshold = amt_data["exemption_phase_out"].get(filing_status)
    amt_rates = amt_data["rates"]
    phase_out_rate = amt_data.get("phase_out_rate", 0.25)  # Default to 25% for older years

    if exemption is None or phase_out_threshold is None:
        raise ValueError(f"Invalid filing status: {filing_status} for federal AMT.")

    # Calculate Alternative Minimum Taxable Income (AMTI)
    # Add back standard deduction and SALT deduction for AMT
    amt_addback = calculate_amt_addback(standard_deduction_used, salt_deduction_used)
    amti = regular_taxable_income + amt_preference_items + amt_addback

    # Calculate phase-out of exemption
    # OBBBA (2025+) uses 50% phase-out rate, older years use 25%
    exemption_reduction = max(0.0, (amti - phase_out_threshold) * phase_out_rate)
    effective_exemption = max(0.0, exemption - exemption_reduction)

    # Calculate net AMTI after exemption
    net_amti = max(0.0, amti - effective_exemption)

    # Calculate tentative minimum tax (TMT)
    tmt = 0.0
    remaining_amti = net_amti

    for bracket in amt_rates:
        if remaining_amti <= 0:
            break

        min_income = bracket["min_income"]
        max_income = bracket["max_income"]
        rate = bracket["rate"]

        taxable_in_bracket = min(remaining_amti, max_income - min_income)
        tmt += taxable_in_bracket * rate
        remaining_amti -= taxable_in_bracket

    return tmt


def calculate_california_amt(
    regular_taxable_income: float,
    amt_preference_items: float,
    filing_status: FilingStatus,
    tax_year: int,
) -> float:
    """Calculate California Alternative Minimum Tax (AMT).

    Args:
        regular_taxable_income: The individual's regular taxable income
            (for CA, this is state AGI)
        amt_preference_items: The total amount of AMT preference items
            (e.g., ISO bargain element)
        filing_status: The tax filing status
        tax_year: The tax year

    Returns:
        California AMT liability (tentative minimum tax)

    Raises:
        ValueError: If brackets are not available or filing status is invalid
    """
    brackets = get_california_brackets(tax_year)
    amt_data = brackets["amt"]

    exemption = amt_data["exemption"].get(filing_status)
    phase_out_threshold = amt_data["exemption_phase_out"].get(filing_status)
    amt_rate = amt_data["rate"]  # California AMT is a flat 7% rate

    if exemption is None or phase_out_threshold is None:
        raise ValueError(f"Invalid filing status: {filing_status} for California AMT.")

    # Calculate Alternative Minimum Taxable Income (AMTI)
    amti = regular_taxable_income + amt_preference_items

    # Calculate phase-out of exemption
    # California uses 25% phase-out rate
    exemption_reduction = max(0.0, (amti - phase_out_threshold) * 0.25)
    effective_exemption = max(0.0, exemption - exemption_reduction)

    # Calculate net AMTI after exemption
    net_amti = max(0.0, amti - effective_exemption)

    # Calculate tentative minimum tax (TMT) for California
    # California AMT is a flat rate on net AMTI
    tmt = net_amti * amt_rate

    return tmt
