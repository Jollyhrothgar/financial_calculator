"""RSU (Restricted Stock Unit) tax calculations."""

from datetime import date
from typing import Literal

from financial_calculator.equity.base import EquityCalculationResult, EquityCalculator
from financial_calculator.equity.vesting import calculate_vested_shares
from financial_calculator.scenarios.models import FilingStatus
from financial_calculator.tax import amt, california, federal


class RSUCalculator(EquityCalculator):
    """Calculator for Restricted Stock Units (RSUs)."""

    def calculate_taxes(
        self,
        grant_date: date,
        shares_granted: int,
        strike_price: float,  # Not used for RSUs, but required by interface
        fmv_at_grant: float,
        vesting_start: date,
        vesting_years: int,
        cliff_years: int,
        vesting_frequency: Literal["monthly", "quarterly", "annual"],
        exercise_date: date,  # Not used for RSUs, but required by interface
        shares_to_exercise: int,  # Not used for RSUs, but required by interface
        sale_date: date,
        shares_to_sell: int,
        fmv_at_exercise: float,  # For RSUs, this is FMV at vesting
        fmv_at_sale: float,
        annual_income: float,
        deductions: float,
        filing_status: FilingStatus,
        tax_year: int,
    ) -> EquityCalculationResult:
        """Calculate RSU tax implications.

        RSUs are taxed as ordinary income at vesting, with capital gains
        on appreciation after vesting. RSUs are generally not subject to AMT.

        Note: For RSUs, exercise_date and shares_to_exercise are not used.
        The vesting date is the taxable event.

        Returns:
            EquityCalculationResult with all tax calculations
        """
        # For RSUs, the sale_date is also effectively the vesting date
        # for tax purposes in immediate sale scenarios
        vested_shares_at_sale_date = calculate_vested_shares(
            grant_date,
            vesting_start,
            vesting_years,
            cliff_years,
            vesting_frequency,
            shares_granted,
            sale_date,  # Vesting is determined by this date
        )

        if vested_shares_at_sale_date == 0:
            raise ValueError("No shares are vested by the proposed sale date.")

        # Ensure we don't try to sell more shares than are vested
        actual_shares_to_sell = min(shares_to_sell, vested_shares_at_sale_date)

        # For RSUs, FMV at exercise is actually FMV at vesting
        fmv_at_vesting = fmv_at_exercise

        # Calculate ordinary income recognized at vesting
        ordinary_income_taxable = actual_shares_to_sell * fmv_at_vesting

        # Calculate capital gain recognized at sale
        # Cost basis for capital gains is FMV at vesting
        cost_basis_for_sold_shares = actual_shares_to_sell * fmv_at_vesting
        gross_sale_value = actual_shares_to_sell * fmv_at_sale
        capital_gain_taxable = max(0.0, gross_sale_value - cost_basis_for_sold_shares)

        # RSUs are generally not subject to AMT
        federal_amt_preference_item = 0.0
        california_amt_preference_item = 0.0

        # Combine ordinary income from other sources with equity ordinary income
        total_ordinary_income = annual_income + ordinary_income_taxable

        # Total taxable income before deductions/credits for regular tax
        total_regular_taxable_income = max(
            0.0, total_ordinary_income + capital_gain_taxable - deductions
        )

        # Calculate Federal and California Ordinary Income Tax
        federal_ordinary_tax = federal.calculate_ordinary_income_tax(
            total_ordinary_income, filing_status, tax_year
        )
        california_ordinary_tax = california.calculate_ordinary_income_tax(
            total_ordinary_income, filing_status, tax_year
        )

        # Calculate Federal and California Capital Gains Tax
        # For RSUs, holding period starts at vesting
        # If sold immediately, it's short-term
        # For simplicity, defaulting to short-term unless explicitly long-term
        is_long_term_cg = False  # Default to short-term for immediate sale scenarios

        federal_capital_gains_tax = federal.calculate_capital_gains_tax(
            capital_gain_taxable,
            total_ordinary_income,
            filing_status,
            tax_year,
            is_long_term_cg,
        )
        california_capital_gains_tax = california.calculate_capital_gains_tax(
            capital_gain_taxable,
            total_ordinary_income,
            filing_status,
            tax_year,
        )

        # Total Regular Tax Liability (for AMT comparison)
        total_federal_regular_tax = federal_ordinary_tax + federal_capital_gains_tax
        total_california_regular_tax = california_ordinary_tax + california_capital_gains_tax

        # Calculate Federal AMT (should be 0 for RSUs)
        federal_tmt = amt.calculate_federal_amt(
            total_regular_taxable_income,
            federal_amt_preference_item,
            filing_status,
            tax_year,
        )
        federal_amt_due = max(0.0, federal_tmt - total_federal_regular_tax)

        # Calculate California AMT (should be 0 for RSUs)
        california_tmt = amt.calculate_california_amt(
            total_regular_taxable_income,
            california_amt_preference_item,
            filing_status,
            tax_year,
        )
        california_amt_due = max(0.0, california_tmt - total_california_regular_tax)

        # Calculate Net Proceeds
        gross_sale_proceeds = gross_sale_value
        total_taxes = (
            federal_ordinary_tax
            + federal_capital_gains_tax
            + federal_amt_due
            + california_ordinary_tax
            + california_capital_gains_tax
            + california_amt_due
        )
        net_proceeds = gross_sale_proceeds - total_taxes  # No exercise cost for RSUs

        return EquityCalculationResult(
            shares_exercisable=vested_shares_at_sale_date,
            shares_to_exercise=0,  # RSUs don't have exercise
            shares_to_sell=actual_shares_to_sell,
            fmv_at_exercise=fmv_at_vesting,
            fmv_at_sale=fmv_at_sale,
            bargain_element_at_exercise=0.0,  # RSUs don't have bargain element
            ordinary_income_recognized=ordinary_income_taxable,
            capital_gain_recognized=capital_gain_taxable,
            federal_ordinary_income_tax=federal_ordinary_tax,
            federal_capital_gains_tax=federal_capital_gains_tax,
            federal_amt_preference_item=federal_amt_preference_item,
            federal_tmt=federal_tmt,
            federal_amt_due=federal_amt_due,
            california_ordinary_income_tax=california_ordinary_tax,
            california_capital_gains_tax=california_capital_gains_tax,
            california_amt_preference_item=california_amt_preference_item,
            california_tmt=california_tmt,
            california_amt_due=california_amt_due,
            total_federal_tax=total_federal_regular_tax + federal_amt_due,
            total_california_tax=total_california_regular_tax + california_amt_due,
            total_tax_liability=total_taxes,
            gross_sale_proceeds=gross_sale_proceeds,
            total_exercise_cost=0.0,  # RSUs don't have exercise cost
            net_proceeds=net_proceeds,
        )
