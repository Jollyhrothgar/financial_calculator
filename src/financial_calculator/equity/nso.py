"""NSO (Non-Qualified Stock Option) tax calculations."""

from datetime import date
from typing import Literal

from financial_calculator.equity.base import EquityCalculationResult, EquityCalculator
from financial_calculator.equity.vesting import calculate_vested_shares
from financial_calculator.scenarios.models import FilingStatus
from financial_calculator.tax import amt, california, federal


class NSOCalculator(EquityCalculator):
    """Calculator for Non-Qualified Stock Options (NSOs)."""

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
        """Calculate NSO tax implications.

        NSOs are taxed as ordinary income at exercise, with capital gains
        on appreciation after exercise. NSOs are generally not subject to AMT.

        Returns:
            EquityCalculationResult with all tax calculations
        """
        # Determine vested and exercisable shares
        vested_shares_at_exercise = calculate_vested_shares(
            grant_date,
            vesting_start,
            vesting_years,
            cliff_years,
            vesting_frequency,
            shares_granted,
            exercise_date,
        )

        exercisable_shares = min(shares_to_exercise, vested_shares_at_exercise)

        if exercisable_shares == 0:
            raise ValueError("No shares are vested or exercisable by the proposed exercise date.")

        # Calculate gains
        total_exercise_cost = exercisable_shares * strike_price
        fmv_at_exercise_value = exercisable_shares * fmv_at_exercise
        fmv_at_sale_value = shares_to_sell * fmv_at_sale

        # NSOs: Ordinary income recognized at exercise
        bargain_element_at_exercise = max(0.0, fmv_at_exercise_value - total_exercise_cost)
        ordinary_income_taxable = bargain_element_at_exercise

        # Cost basis for capital gains is FMV at exercise
        cost_basis_for_sold_shares = shares_to_sell * fmv_at_exercise
        capital_gain_taxable = max(0.0, fmv_at_sale_value - cost_basis_for_sold_shares)

        # NSOs are generally not subject to AMT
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
        holding_period_from_exercise_to_sale = (sale_date - exercise_date).days
        is_long_term_cg = holding_period_from_exercise_to_sale >= 365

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

        # Total Regular Tax Liability (for AMT comparison - though NSOs usually don't trigger AMT)
        total_federal_regular_tax = federal_ordinary_tax + federal_capital_gains_tax
        total_california_regular_tax = california_ordinary_tax + california_capital_gains_tax

        # Calculate Federal AMT (should be 0 for NSOs)
        federal_tmt = amt.calculate_federal_amt(
            total_regular_taxable_income,
            federal_amt_preference_item,
            filing_status,
            tax_year,
        )
        federal_amt_due = max(0.0, federal_tmt - total_federal_regular_tax)

        # Calculate California AMT (should be 0 for NSOs)
        california_tmt = amt.calculate_california_amt(
            total_regular_taxable_income,
            california_amt_preference_item,
            filing_status,
            tax_year,
        )
        california_amt_due = max(0.0, california_tmt - total_california_regular_tax)

        # Calculate Net Proceeds
        gross_sale_proceeds = fmv_at_sale_value
        total_taxes = (
            federal_ordinary_tax
            + federal_capital_gains_tax
            + federal_amt_due
            + california_ordinary_tax
            + california_capital_gains_tax
            + california_amt_due
        )
        net_proceeds = gross_sale_proceeds - total_exercise_cost - total_taxes

        return EquityCalculationResult(
            shares_exercisable=exercisable_shares,
            shares_to_exercise=shares_to_exercise,
            shares_to_sell=shares_to_sell,
            fmv_at_exercise=fmv_at_exercise,
            fmv_at_sale=fmv_at_sale,
            bargain_element_at_exercise=bargain_element_at_exercise,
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
            total_exercise_cost=total_exercise_cost,
            net_proceeds=net_proceeds,
        )
