"""Base equity classes and interfaces."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date
from typing import Literal

from financial_calculator.scenarios.models import FilingStatus


@dataclass
class EquityCalculationResult:
    """Result of an equity tax calculation."""

    # Share information
    shares_exercisable: int
    shares_to_exercise: int
    shares_to_sell: int

    # Valuation
    fmv_at_exercise: float
    fmv_at_sale: float
    bargain_element_at_exercise: float

    # Taxable amounts
    ordinary_income_recognized: float
    capital_gain_recognized: float

    # Federal taxes
    federal_ordinary_income_tax: float
    federal_capital_gains_tax: float
    federal_amt_preference_item: float
    federal_tmt: float
    federal_amt_due: float

    # California taxes
    california_ordinary_income_tax: float
    california_capital_gains_tax: float
    california_amt_preference_item: float
    california_tmt: float
    california_amt_due: float

    # Totals
    total_federal_tax: float
    total_california_tax: float
    total_tax_liability: float

    # Financial summary
    gross_sale_proceeds: float
    total_exercise_cost: float
    net_proceeds: float

    # QSBS information (optional, with defaults)
    qsbs_eligible: bool = False
    qsbs_federal_exclusion: float = 0.0
    qsbs_california_gap_warning: bool = False


class EquityCalculator(ABC):
    """Base class for equity type calculators."""

    @abstractmethod
    def calculate_taxes(
        self,
        grant_date: date,
        shares_granted: int,
        strike_price: float,
        fmv_at_grant: float,
        vesting_start: date,
        vesting_years: int,
        cliff_years: int,
        vesting_frequency: Literal["monthly", "quarterly", "annual"],
        exercise_date: date,
        shares_to_exercise: int,
        sale_date: date,
        shares_to_sell: int,
        fmv_at_exercise: float,
        fmv_at_sale: float,
        annual_income: float,
        deductions: float,
        filing_status: FilingStatus,
        tax_year: int,
    ) -> EquityCalculationResult:
        """Calculate tax implications for this equity type.

        Args:
            grant_date: Date equity was granted
            shares_granted: Total shares granted
            strike_price: Exercise price per share
            fmv_at_grant: Fair market value at grant
            vesting_start: Date vesting begins
            vesting_years: Total vesting period in years
            cliff_years: Cliff period in years
            vesting_frequency: How often shares vest
            exercise_date: Proposed exercise date
            shares_to_exercise: Number of shares to exercise
            sale_date: Proposed sale date
            shares_to_sell: Number of shares to sell
            fmv_at_exercise: FMV per share at exercise
            fmv_at_sale: FMV per share at sale
            annual_income: Annual ordinary income
            deductions: Estimated deductions/credits
            filing_status: Tax filing status
            tax_year: Tax year for calculations

        Returns:
            EquityCalculationResult with all tax calculations
        """
        pass
