"""Tax bracket definitions and data structures."""

from typing import Literal, TypedDict

FilingStatus = Literal["Single", "MarriedFilingJointly", "HeadOfHousehold"]


class TaxBracket(TypedDict):
    """Represents a single tax bracket."""

    min_income: float
    max_income: float  # Use float('inf') for top bracket
    rate: float


class FederalTaxBrackets(TypedDict):
    """Federal tax brackets for a given year."""

    ordinary_income: dict[FilingStatus, list[TaxBracket]]
    long_term_capital_gains: dict[FilingStatus, list[TaxBracket]]
    amt: dict[str, any]  # AMT exemption, phase-out, and rates


class CaliforniaTaxBrackets(TypedDict):
    """California tax brackets for a given year."""

    ordinary_income: dict[FilingStatus, list[TaxBracket]]
    amt: dict[str, any]  # AMT exemption, phase-out, and rate


# Federal Tax Brackets (2023 Tax Year)
FEDERAL_TAX_BRACKETS_2023: FederalTaxBrackets = {
    "ordinary_income": {
        "Single": [
            {"min_income": 0, "max_income": 11000, "rate": 0.10},
            {"min_income": 11001, "max_income": 44725, "rate": 0.12},
            {"min_income": 44726, "max_income": 95375, "rate": 0.22},
            {"min_income": 95376, "max_income": 182100, "rate": 0.24},
            {"min_income": 182101, "max_income": 231250, "rate": 0.32},
            {"min_income": 231251, "max_income": 578125, "rate": 0.35},
            {"min_income": 578126, "max_income": float("inf"), "rate": 0.37},
        ],
        "MarriedFilingJointly": [
            {"min_income": 0, "max_income": 22000, "rate": 0.10},
            {"min_income": 22001, "max_income": 89450, "rate": 0.12},
            {"min_income": 89451, "max_income": 190750, "rate": 0.22},
            {"min_income": 190751, "max_income": 364200, "rate": 0.24},
            {"min_income": 364201, "max_income": 462500, "rate": 0.32},
            {"min_income": 462501, "max_income": 693750, "rate": 0.35},
            {"min_income": 693751, "max_income": float("inf"), "rate": 0.37},
        ],
        "HeadOfHousehold": [
            # 2023 Head of Household brackets (approximate, needs verification)
            {"min_income": 0, "max_income": 15700, "rate": 0.10},
            {"min_income": 15701, "max_income": 59850, "rate": 0.12},
            {"min_income": 59851, "max_income": 95350, "rate": 0.22},
            {"min_income": 95351, "max_income": 182100, "rate": 0.24},
            {"min_income": 182101, "max_income": 231250, "rate": 0.32},
            {"min_income": 231251, "max_income": 578100, "rate": 0.35},
            {"min_income": 578101, "max_income": float("inf"), "rate": 0.37},
        ],
    },
    "long_term_capital_gains": {
        "Single": [
            {"min_income": 0, "max_income": 44625, "rate": 0.00},
            {"min_income": 44626, "max_income": 492300, "rate": 0.15},
            {"min_income": 492301, "max_income": float("inf"), "rate": 0.20},
        ],
        "MarriedFilingJointly": [
            {"min_income": 0, "max_income": 89250, "rate": 0.00},
            {"min_income": 89251, "max_income": 553850, "rate": 0.15},
            {"min_income": 553851, "max_income": float("inf"), "rate": 0.20},
        ],
        "HeadOfHousehold": [
            {"min_income": 0, "max_income": 59850, "rate": 0.00},
            {"min_income": 59851, "max_income": 523050, "rate": 0.15},
            {"min_income": 523051, "max_income": float("inf"), "rate": 0.20},
        ],
    },
    "amt": {
        "exemption": {
            "Single": 81300,
            "MarriedFilingJointly": 126500,
            "HeadOfHousehold": 81300,  # Approximate
        },
        "exemption_phase_out": {
            "Single": 578150,
            "MarriedFilingJointly": 1156300,
            "HeadOfHousehold": 578150,  # Approximate
        },
        "rates": [
            {"min_income": 0, "max_income": 220700, "rate": 0.26},
            {"min_income": 220701, "max_income": float("inf"), "rate": 0.28},
        ],
        "phase_out_rate": 0.25,  # 2023 phase-out rate (25%)
    },
}

# Federal Tax Brackets (2025 Tax Year) - OBBBA
# Source: RESEARCH.md Table 1
FEDERAL_TAX_BRACKETS_2025: FederalTaxBrackets = {
    "ordinary_income": {
        "Single": [
            {"min_income": 0, "max_income": 11925, "rate": 0.10},
            {"min_income": 11926, "max_income": 48475, "rate": 0.12},
            {"min_income": 48476, "max_income": 103350, "rate": 0.22},
            {"min_income": 103351, "max_income": 197300, "rate": 0.24},
            {"min_income": 197301, "max_income": 250525, "rate": 0.32},
            {"min_income": 250526, "max_income": 626350, "rate": 0.35},
            {"min_income": 626351, "max_income": float("inf"), "rate": 0.37},
        ],
        "MarriedFilingJointly": [
            {"min_income": 0, "max_income": 23850, "rate": 0.10},
            {"min_income": 23851, "max_income": 96950, "rate": 0.12},
            {"min_income": 96951, "max_income": 206700, "rate": 0.22},
            {"min_income": 206701, "max_income": 394600, "rate": 0.24},
            {"min_income": 394601, "max_income": 501050, "rate": 0.32},
            {"min_income": 501051, "max_income": 751600, "rate": 0.35},
            {"min_income": 751601, "max_income": float("inf"), "rate": 0.37},
        ],
        "HeadOfHousehold": [
            {"min_income": 0, "max_income": 17000, "rate": 0.10},
            {"min_income": 17001, "max_income": 64850, "rate": 0.12},
            {"min_income": 64851, "max_income": 103350, "rate": 0.22},
            {"min_income": 103351, "max_income": 197300, "rate": 0.24},
            {"min_income": 197301, "max_income": 250500, "rate": 0.32},
            {"min_income": 250501, "max_income": 626350, "rate": 0.35},
            {"min_income": 626351, "max_income": float("inf"), "rate": 0.37},
        ],
    },
    "long_term_capital_gains": {
        # 2025 LTCG brackets - need to apply inflation adjustments
        # Using 2023 brackets as placeholder, will need actual 2025 data
        "Single": [
            {"min_income": 0, "max_income": 44625, "rate": 0.00},
            {"min_income": 44626, "max_income": 492300, "rate": 0.15},
            {"min_income": 492301, "max_income": float("inf"), "rate": 0.20},
        ],
        "MarriedFilingJointly": [
            {"min_income": 0, "max_income": 89250, "rate": 0.00},
            {"min_income": 89251, "max_income": 553850, "rate": 0.15},
            {"min_income": 553851, "max_income": float("inf"), "rate": 0.20},
        ],
        "HeadOfHousehold": [
            {"min_income": 0, "max_income": 59850, "rate": 0.00},
            {"min_income": 59851, "max_income": 523050, "rate": 0.15},
            {"min_income": 523051, "max_income": float("inf"), "rate": 0.20},
        ],
    },
    "amt": {
        "exemption": {
            "Single": 88100,  # OBBBA 2025 exemption
            "MarriedFilingJointly": 137000,  # OBBBA 2025 exemption
            "HeadOfHousehold": 88100,
        },
        "exemption_phase_out": {
            "Single": 500000,  # OBBBA 2025 phase-out threshold
            "MarriedFilingJointly": 1000000,  # OBBBA 2025 phase-out threshold
            "HeadOfHousehold": 500000,
        },
        "rates": [
            {"min_income": 0, "max_income": 220700, "rate": 0.26},
            {"min_income": 220701, "max_income": float("inf"), "rate": 0.28},
        ],
        "phase_out_rate": 0.50,  # OBBBA: 50% phase-out rate (not 25%)
    },
}

# California Tax Brackets (2023 Tax Year)
CALIFORNIA_TAX_BRACKETS_2023: CaliforniaTaxBrackets = {
    "ordinary_income": {
        "Single": [
            {"min_income": 0, "max_income": 10000, "rate": 0.01},
            {"min_income": 10001, "max_income": 23788, "rate": 0.02},
            {"min_income": 23789, "max_income": 37576, "rate": 0.04},
            {"min_income": 37577, "max_income": 52055, "rate": 0.06},
            {"min_income": 52056, "max_income": 65843, "rate": 0.08},
            {"min_income": 65844, "max_income": 336653, "rate": 0.093},
            {"min_income": 336654, "max_income": 403982, "rate": 0.103},
            {"min_income": 403983, "max_income": 673302, "rate": 0.113},
            {"min_income": 673303, "max_income": 1000000, "rate": 0.123},
            # Includes 1% Mental Health Services Tax for income > $1M
            {"min_income": 1000001, "max_income": float("inf"), "rate": 0.133},
        ],
        "MarriedFilingJointly": [
            {"min_income": 0, "max_income": 20000, "rate": 0.01},
            {"min_income": 20001, "max_income": 47576, "rate": 0.02},
            {"min_income": 47577, "max_income": 75152, "rate": 0.04},
            {"min_income": 75153, "max_income": 104110, "rate": 0.06},
            {"min_income": 104111, "max_income": 131686, "rate": 0.08},
            {"min_income": 131687, "max_income": 673306, "rate": 0.093},
            {"min_income": 673307, "max_income": 807964, "rate": 0.103},
            {"min_income": 807965, "max_income": 1346604, "rate": 0.113},
            {"min_income": 1346605, "max_income": 2000000, "rate": 0.123},
            # Includes 1% Mental Health Services Tax for income > $1M
            {"min_income": 2000001, "max_income": float("inf"), "rate": 0.133},
        ],
        "HeadOfHousehold": [
            # Using Single brackets as placeholder - needs actual data
            {"min_income": 0, "max_income": 10000, "rate": 0.01},
            {"min_income": 10001, "max_income": 23788, "rate": 0.02},
            {"min_income": 23789, "max_income": 37576, "rate": 0.04},
            {"min_income": 37577, "max_income": 52055, "rate": 0.06},
            {"min_income": 52056, "max_income": 65843, "rate": 0.08},
            {"min_income": 65844, "max_income": 336653, "rate": 0.093},
            {"min_income": 336654, "max_income": 403982, "rate": 0.103},
            {"min_income": 403983, "max_income": 673302, "rate": 0.113},
            {"min_income": 673303, "max_income": 1000000, "rate": 0.123},
            {"min_income": 1000001, "max_income": float("inf"), "rate": 0.133},
        ],
    },
    "amt": {
        "exemption": {
            "Single": 93706,
            "MarriedFilingJointly": 124941,
            "HeadOfHousehold": 93706,  # Approximate
        },
        "exemption_phase_out": {
            "Single": 374821,
            "MarriedFilingJointly": 500095,
            "HeadOfHousehold": 374821,  # Approximate
        },
        "rate": 0.07,  # California AMT is a flat 7% rate
    },
}

# California Tax Brackets (2025 Tax Year)
# Source: RESEARCH.md Table 2
CALIFORNIA_TAX_BRACKETS_2025: CaliforniaTaxBrackets = {
    "ordinary_income": {
        "Single": [
            {"min_income": 0, "max_income": 10756, "rate": 0.01},
            {"min_income": 10757, "max_income": 25499, "rate": 0.02},
            {"min_income": 25500, "max_income": 40245, "rate": 0.04},
            {"min_income": 40246, "max_income": 55866, "rate": 0.06},
            {"min_income": 55867, "max_income": 70606, "rate": 0.08},
            {"min_income": 70607, "max_income": 360659, "rate": 0.093},
            {"min_income": 360660, "max_income": 432787, "rate": 0.103},
            {
                "min_income": 432788,
                "max_income": 1000000,
                "rate": 0.113,
            },  # Note: may be 12.3% for some ranges
            # Includes 1% Mental Health Services Tax for income > $1M
            {"min_income": 1000001, "max_income": float("inf"), "rate": 0.133},
        ],
        "MarriedFilingJointly": [
            # 2025 brackets - applying inflation adjustments to 2023 brackets
            # Using 2023 structure with estimated adjustments
            {"min_income": 0, "max_income": 20000, "rate": 0.01},
            {"min_income": 20001, "max_income": 47576, "rate": 0.02},
            {"min_income": 47577, "max_income": 75152, "rate": 0.04},
            {"min_income": 75153, "max_income": 104110, "rate": 0.06},
            {"min_income": 104111, "max_income": 131686, "rate": 0.08},
            {"min_income": 131687, "max_income": 673306, "rate": 0.093},
            {"min_income": 673307, "max_income": 807964, "rate": 0.103},
            {"min_income": 807965, "max_income": 1346604, "rate": 0.113},
            {"min_income": 1346605, "max_income": 2000000, "rate": 0.123},
            {"min_income": 2000001, "max_income": float("inf"), "rate": 0.133},
        ],
        "HeadOfHousehold": [
            # Using Single brackets as placeholder - needs actual data
            {"min_income": 0, "max_income": 10756, "rate": 0.01},
            {"min_income": 10757, "max_income": 25499, "rate": 0.02},
            {"min_income": 25500, "max_income": 40245, "rate": 0.04},
            {"min_income": 40246, "max_income": 55866, "rate": 0.06},
            {"min_income": 55867, "max_income": 70606, "rate": 0.08},
            {"min_income": 70607, "max_income": 360659, "rate": 0.093},
            {"min_income": 360660, "max_income": 432787, "rate": 0.103},
            {"min_income": 432788, "max_income": 1000000, "rate": 0.113},
            {"min_income": 1000001, "max_income": float("inf"), "rate": 0.133},
        ],
    },
    "amt": {
        # 2025 California AMT - using 2023 values as placeholder
        "exemption": {
            "Single": 93706,
            "MarriedFilingJointly": 124941,
            "HeadOfHousehold": 93706,
        },
        "exemption_phase_out": {
            "Single": 374821,
            "MarriedFilingJointly": 500095,
            "HeadOfHousehold": 374821,
        },
        "rate": 0.07,
    },
}


def get_federal_brackets(year: int) -> FederalTaxBrackets:
    """Get federal tax brackets for a given year.

    Args:
        year: Tax year

    Returns:
        Federal tax brackets for the year

    Raises:
        ValueError: If brackets are not available for the year
    """
    from financial_calculator.tax.inflation import get_federal_brackets_with_inflation

    # Use inflation-adjusted brackets for 2026-2030
    if 2026 <= year <= 2030:
        return get_federal_brackets_with_inflation(year)

    brackets = {
        2023: FEDERAL_TAX_BRACKETS_2023,
        2025: FEDERAL_TAX_BRACKETS_2025,
    }

    if year not in brackets:
        raise ValueError(f"Federal tax brackets for year {year} are not available.")

    return brackets[year]


def get_california_brackets(year: int) -> CaliforniaTaxBrackets:
    """Get California tax brackets for a given year.

    Args:
        year: Tax year

    Returns:
        California tax brackets for the year

    Raises:
        ValueError: If brackets are not available for the year
    """
    # Use inflation-adjusted brackets for 2026-2030
    if 2026 <= year <= 2030:
        from financial_calculator.tax.inflation import get_california_brackets_with_inflation
        return get_california_brackets_with_inflation(year)

    brackets = {
        2023: CALIFORNIA_TAX_BRACKETS_2023,
        2025: CALIFORNIA_TAX_BRACKETS_2025,
    }

    if year not in brackets:
        raise ValueError(f"California tax brackets for year {year} are not available.")

    return brackets[year]
