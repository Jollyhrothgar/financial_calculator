"""ISO (Incentive Stock Option) tax calculations."""

from datetime import date, timedelta
from typing import Literal

from financial_calculator.equity.base import EquityCalculationResult, EquityCalculator
from financial_calculator.equity.vesting import calculate_vested_shares
from financial_calculator.equity.qsbs import (
    QSBSEligibility,
    calculate_qsbs_exclusion,
    check_qsbs_eligibility,
)
from financial_calculator.scenarios.models import FilingStatus
from financial_calculator.tax import amt, california, federal


class ISOCalculator(EquityCalculator):
    """Calculator for Incentive Stock Options (ISOs)."""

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
        disposition_type: Literal["qualifying", "disqualifying"] = "qualifying",
        # QSBS parameters (optional)
        is_c_corp: bool = False,
        gross_assets_under_50m: bool = False,
        acquired_at_issuance: bool = False,
        section_83b_election: bool = False,
        section_83b_election_date: date | None = None,
    ) -> EquityCalculationResult:
        """Calculate ISO tax implications.

        Args:
            disposition_type: 'qualifying' or 'disqualifying' disposition
            ... (other args from base class)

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

        # For early exercise with 83(b) election, allow exercising unvested shares
        # Early exercise is allowed if 83(b) election is made and exercise is before cliff ends
        from datetime import timedelta
        cliff_end_date = vesting_start.replace(year=vesting_start.year + cliff_years)
        if (
            section_83b_election
            and exercise_date < cliff_end_date
            and vested_shares_at_exercise == 0
        ):
            # Early exercise allowed - can exercise all shares even if not vested
            exercisable_shares = shares_to_exercise
        else:
            exercisable_shares = min(shares_to_exercise, vested_shares_at_exercise)

        if exercisable_shares == 0:
            raise ValueError("No shares are vested or exercisable by the proposed exercise date.")

        # Calculate gains and bargain element
        total_exercise_cost = exercisable_shares * strike_price
        fmv_at_exercise_value = exercisable_shares * fmv_at_exercise
        fmv_at_sale_value = shares_to_sell * fmv_at_sale

        bargain_element_at_exercise = max(0.0, fmv_at_exercise_value - total_exercise_cost)

        # Holding periods for ISOs
        holding_period_from_grant_to_sale = (sale_date - grant_date).days
        holding_period_from_exercise_to_sale = (sale_date - exercise_date).days

        is_qualifying_disposition = holding_period_from_grant_to_sale >= (
            2 * 365
        ) and holding_period_from_exercise_to_sale >= (1 * 365)

        # Override disposition type if dates don't match
        if disposition_type == "qualifying" and not is_qualifying_disposition:
            disposition_type = "disqualifying"

        # Calculate taxable amounts based on disposition type
        if disposition_type == "disqualifying":
            # Ordinary income is the lesser of:
            # 1) FMV at exercise - strike price
            # 2) Sale price - strike price
            income_from_exercise = bargain_element_at_exercise
            income_from_sale = max(0.0, fmv_at_sale_value - (shares_to_sell * strike_price))
            ordinary_income_taxable = min(income_from_exercise, income_from_sale)

            # Capital gains: Sale price - (Adjusted Basis)
            adjusted_basis = (shares_to_sell * strike_price) + ordinary_income_taxable
            capital_gain_taxable = max(0.0, fmv_at_sale_value - adjusted_basis)

            # For disqualifying disposition, AMT preference item is reversed
            federal_amt_preference_item = 0.0
            california_amt_preference_item = 0.0
        else:  # Qualifying disposition
            # No ordinary income at exercise or sale for qualifying disposition
            ordinary_income_taxable = 0.0

            # Capital gains: Sale price - strike price (all long-term)
            capital_gain_taxable = max(0.0, fmv_at_sale_value - (shares_to_sell * strike_price))

            # AMT preference item at exercise for qualifying disposition
            federal_amt_preference_item = bargain_element_at_exercise
            california_amt_preference_item = bargain_element_at_exercise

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

        # Check QSBS eligibility and calculate exclusion
        qsbs_eligibility = check_qsbs_eligibility(
            grant_date=grant_date,
            exercise_date=exercise_date,
            sale_date=sale_date,
            is_c_corp=is_c_corp,
            gross_assets_under_50m=gross_assets_under_50m,
            acquired_at_issuance=acquired_at_issuance,
            section_83b_election=section_83b_election,
            section_83b_election_date=section_83b_election_date,
        )

        # Calculate QSBS exclusion
        # Basis for QSBS is strike price (for qualifying ISO disposition)
        qsbs_basis = shares_to_sell * strike_price
        qsbs_exclusion_result = calculate_qsbs_exclusion(
            capital_gain=capital_gain_taxable,
            basis=qsbs_basis,
            eligibility=qsbs_eligibility,
        )

        # Adjust capital gains for QSBS exclusion
        # Federal: exclude QSBS amount from taxable gain
        federal_taxable_capital_gain = qsbs_exclusion_result.federal_taxable_gain
        # California: no exclusion, all gains taxable
        california_taxable_capital_gain = qsbs_exclusion_result.california_taxable_gain

        # Calculate Federal and California Capital Gains Tax
        is_long_term_cg = (
            disposition_type == "qualifying" or holding_period_from_exercise_to_sale >= 365
        )

        federal_capital_gains_tax = federal.calculate_capital_gains_tax(
            federal_taxable_capital_gain,  # Use QSBS-adjusted gain
            total_ordinary_income,
            filing_status,
            tax_year,
            is_long_term_cg,
        )
        california_capital_gains_tax = california.calculate_capital_gains_tax(
            california_taxable_capital_gain,  # No QSBS exclusion in CA
            total_ordinary_income,
            filing_status,
            tax_year,
        )

        # Total Regular Tax Liability (for AMT comparison)
        total_federal_regular_tax = federal_ordinary_tax + federal_capital_gains_tax
        total_california_regular_tax = california_ordinary_tax + california_capital_gains_tax

        # Calculate Federal AMT
        federal_tmt = amt.calculate_federal_amt(
            total_regular_taxable_income,
            federal_amt_preference_item,
            filing_status,
            tax_year,
        )
        federal_amt_due = max(0.0, federal_tmt - total_federal_regular_tax)

        # Calculate California AMT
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
            qsbs_eligible=qsbs_eligibility.is_eligible,
            qsbs_federal_exclusion=qsbs_exclusion_result.federal_exclusion_amount,
            qsbs_california_gap_warning=qsbs_exclusion_result.california_gap_warning,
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
