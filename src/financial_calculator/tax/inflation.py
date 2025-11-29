"""Inflation adjustments for tax brackets (OBBBA 2026-2030)."""

from financial_calculator.tax.brackets import (
    FederalTaxBrackets,
    FEDERAL_TAX_BRACKETS_2025,
)


def apply_inflation_adjustment(
    base_brackets: FederalTaxBrackets,
    year: int,
) -> FederalTaxBrackets:
    """Apply OBBBA inflation adjustments to tax brackets.

    OBBBA mandates:
    - 4% inflation adjustment for bottom two brackets (10%, 12%) for 2026-2030
    - 2.3% inflation adjustment for higher brackets (2026-2030)

    Args:
        base_brackets: Base brackets (typically 2025)
        year: Target year (2026-2030)

    Returns:
        Adjusted tax brackets for the target year

    Raises:
        ValueError: If year is not in the valid range (2026-2030)
    """
    if year < 2026 or year > 2030:
        raise ValueError(f"Inflation adjustments only apply to years 2026-2030, got {year}")

    years_from_base = year - 2025

    # Calculate cumulative inflation factors
    # Lower brackets: 4% per year
    lower_bracket_factor = (1.04) ** years_from_base

    # Higher brackets: 2.3% per year
    higher_bracket_factor = (1.023) ** years_from_base

    # Create a copy of the base brackets
    adjusted_brackets: FederalTaxBrackets = {
        "ordinary_income": {},
        "long_term_capital_gains": {},
        "amt": base_brackets["amt"].copy(),  # AMT brackets don't change
    }

    # Adjust ordinary income brackets
    for filing_status, brackets in base_brackets["ordinary_income"].items():
        adjusted_brackets["ordinary_income"][filing_status] = []
        for bracket in brackets:
            min_income = bracket["min_income"]
            max_income = bracket["max_income"]
            rate = bracket["rate"]

            # Determine which inflation factor to use
            # 10% and 12% brackets use 4%, others use 2.3%
            if rate <= 0.12:
                factor = lower_bracket_factor
            else:
                factor = higher_bracket_factor

            # Adjust bracket thresholds (but not the first bracket which starts at 0)
            if min_income > 0:
                adjusted_min = round(min_income * factor)
            else:
                adjusted_min = 0.0

            if max_income != float("inf"):
                adjusted_max = round(max_income * factor)
            else:
                adjusted_max = float("inf")

            adjusted_brackets["ordinary_income"][filing_status].append(
                {
                    "min_income": adjusted_min,
                    "max_income": adjusted_max,
                    "rate": rate,
                }
            )

    # Adjust long-term capital gains brackets
    for filing_status, brackets in base_brackets["long_term_capital_gains"].items():
        adjusted_brackets["long_term_capital_gains"][filing_status] = []
        for bracket in brackets:
            min_income = bracket["min_income"]
            max_income = bracket["max_income"]
            rate = bracket["rate"]

            # LTCG brackets use 2.3% adjustment (they're higher brackets)
            factor = higher_bracket_factor

            if min_income > 0:
                adjusted_min = round(min_income * factor)
            else:
                adjusted_min = 0.0

            if max_income != float("inf"):
                adjusted_max = round(max_income * factor)
            else:
                adjusted_max = float("inf")

            adjusted_brackets["long_term_capital_gains"][filing_status].append(
                {
                    "min_income": adjusted_min,
                    "max_income": adjusted_max,
                    "rate": rate,
                }
            )

    return adjusted_brackets


def get_federal_brackets_with_inflation(year: int) -> FederalTaxBrackets:
    """Get federal tax brackets for a year, applying inflation adjustments if needed.

    Args:
        year: Tax year

    Returns:
        Federal tax brackets for the year

    Raises:
        ValueError: If brackets are not available for the year
    """
    if year == 2025:
        return FEDERAL_TAX_BRACKETS_2025
    elif 2026 <= year <= 2030:
        return apply_inflation_adjustment(FEDERAL_TAX_BRACKETS_2025, year)
    else:
        raise ValueError(f"Federal tax brackets for year {year} are not available.")
