"""Inflation adjustments for tax brackets (2026-2030)."""

from financial_calculator.tax.brackets import (
    CALIFORNIA_TAX_BRACKETS_2025,
    FEDERAL_TAX_BRACKETS_2025,
    CaliforniaTaxBrackets,
    FederalTaxBrackets,
)


def get_federal_brackets_with_inflation(year: int) -> FederalTaxBrackets:
    """Get federal tax brackets with inflation adjustments for 2026-2030.

    Applies inflation adjustments:
    - 4% for lower brackets (10%, 12%)
    - 2.3% for higher brackets (22%+)

    Args:
        year: Tax year (2026-2030)

    Returns:
        Inflation-adjusted federal tax brackets

    Raises:
        ValueError: If year is outside 2026-2030 range
    """
    if not (2026 <= year <= 2030):
        raise ValueError(f"Inflation adjustments only available for 2026-2030, got {year}")

    base_year = 2025
    years_from_base = year - base_year

    # Get base brackets
    base_brackets = FEDERAL_TAX_BRACKETS_2025

    # Calculate inflation factors
    # Lower brackets: 4% per year
    lower_inflation_factor = (1.04) ** years_from_base
    # Higher brackets: 2.3% per year
    higher_inflation_factor = (1.023) ** years_from_base

    # Apply inflation to brackets
    # AMT brackets are a dict, need to copy properly
    import copy

    amt_copy = copy.deepcopy(base_brackets["amt"])

    adjusted_brackets: FederalTaxBrackets = {
        "ordinary_income": {},
        "long_term_capital_gains": {},
        "amt": amt_copy,
    }

    # Adjust ordinary income brackets
    for filing_status, brackets in base_brackets["ordinary_income"].items():
        adjusted_brackets["ordinary_income"][filing_status] = []
        for bracket in brackets:
            # Determine which inflation factor to use based on rate
            rate = bracket["rate"]
            if rate <= 0.12:  # 10% or 12% brackets
                inflation_factor = lower_inflation_factor
            else:  # 22%+ brackets
                inflation_factor = higher_inflation_factor

            # Adjust income thresholds
            min_income = bracket["min_income"] * inflation_factor
            if bracket["max_income"] is not None and bracket["max_income"] != float("inf"):
                max_income = bracket["max_income"] * inflation_factor
            else:
                max_income = bracket["max_income"]

            adjusted_brackets["ordinary_income"][filing_status].append(
                {
                    "min_income": min_income,
                    "max_income": max_income,
                    "rate": rate,
                }
            )

    # Adjust long-term capital gains brackets
    for filing_status, brackets in base_brackets["long_term_capital_gains"].items():
        adjusted_brackets["long_term_capital_gains"][filing_status] = []
        for bracket in brackets:
            # LTCG brackets use 2.3% adjustment (they're higher brackets)
            inflation_factor = higher_inflation_factor

            # Adjust income thresholds
            min_income = bracket["min_income"] * inflation_factor
            if bracket["max_income"] is not None and bracket["max_income"] != float("inf"):
                max_income = bracket["max_income"] * inflation_factor
            else:
                max_income = bracket["max_income"]

            adjusted_brackets["long_term_capital_gains"][filing_status].append(
                {
                    "min_income": min_income,
                    "max_income": max_income,
                    "rate": rate,
                }
            )

    return adjusted_brackets


def get_california_brackets_with_inflation(year: int) -> CaliforniaTaxBrackets:
    """Get California tax brackets with inflation adjustments for 2026-2030.

    Applies inflation adjustments:
    - 4% for lower brackets
    - 2.3% for higher brackets

    Args:
        year: Tax year (2026-2030)

    Returns:
        Inflation-adjusted California tax brackets

    Raises:
        ValueError: If year is outside 2026-2030 range
    """
    if not (2026 <= year <= 2030):
        raise ValueError(f"Inflation adjustments only available for 2026-2030, got {year}")

    base_year = 2025
    years_from_base = year - base_year

    # Get base brackets
    base_brackets = CALIFORNIA_TAX_BRACKETS_2025

    # Calculate inflation factors
    # Lower brackets: 4% per year
    lower_inflation_factor = (1.04) ** years_from_base
    # Higher brackets: 2.3% per year
    higher_inflation_factor = (1.023) ** years_from_base

    # Apply inflation to brackets
    # Structure: {"ordinary_income": {"Single": [...], ...}, "amt": {...}}
    adjusted_brackets: CaliforniaTaxBrackets = {
        "ordinary_income": {},
        "amt": base_brackets["amt"].copy() if "amt" in base_brackets else {},
    }

    # Adjust ordinary income brackets
    for filing_status, brackets in base_brackets["ordinary_income"].items():
        adjusted_brackets["ordinary_income"][filing_status] = []
        for bracket in brackets:
            # bracket is a dict with min_income, max_income, rate
            adjusted_bracket = bracket.copy()
            # Determine which inflation factor to use based on rate
            rate = bracket["rate"]
            if rate <= 0.08:  # Lower brackets (1%, 2%, 4%, 6%, 8%)
                inflation_factor = lower_inflation_factor
            else:  # Higher brackets (9.3%+)
                inflation_factor = higher_inflation_factor

            # Adjust income thresholds
            adjusted_bracket["min_income"] = bracket["min_income"] * inflation_factor
            if bracket["max_income"] is not None and bracket["max_income"] != float("inf"):
                adjusted_bracket["max_income"] = bracket["max_income"] * inflation_factor
            else:
                adjusted_bracket["max_income"] = bracket["max_income"]

            adjusted_brackets["ordinary_income"][filing_status].append(adjusted_bracket)

    return adjusted_brackets
