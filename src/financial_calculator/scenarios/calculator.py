"""Scenario calculation and modeling."""

from dataclasses import dataclass
from datetime import date
from typing import Any, Literal, Optional

import numpy as np

from financial_calculator.equity.base import EquityCalculationResult
from financial_calculator.equity.iso import ISOCalculator
from financial_calculator.equity.nso import NSOCalculator
from financial_calculator.equity.rsu import RSUCalculator
from financial_calculator.scenarios.models import (
    EquityGrant,
    ExerciseScenario,
    PersonalInfo,
    Scenario,
    VestingSchedule,
)
from financial_calculator.tax.amt_crossover import calculate_amt_crossover_point
from financial_calculator.uncertainty.distributions import Distribution
from financial_calculator.uncertainty.monte_carlo import MonteCarloResult, run_monte_carlo
from financial_calculator.uncertainty.wrapper import UncertainValue, make_uncertain
from financial_calculator.utils.dates import get_tax_year


@dataclass
class ScenarioResult:
    """Result of a scenario calculation."""

    scenario_name: str
    fmv_date: Optional[date] = None
    fmv_per_share: Optional[float] = None
    calculation_result: Optional[EquityCalculationResult] = None
    error: Optional[str] = None
    amt_crossover: Optional[float] = None  # Maximum ISO spread without AMT


def calculate_scenario(
    scenario: Scenario,
    # QSBS parameters (optional)
    is_c_corp: bool = False,
    gross_assets_under_50m: bool = False,
    acquired_at_issuance: bool = False,
    section_83b_election: bool = False,
    section_83b_election_date: Optional[date] = None,
    # ISO-specific parameters
    disposition_type: Literal["qualifying", "disqualifying"] = "qualifying",
) -> EquityCalculationResult:
    """Calculate tax implications for a single scenario.

    Args:
        scenario: Complete scenario with equity, vesting, exercise, and personal info
        is_c_corp: Whether the issuer is a C-Corporation (for QSBS)
        gross_assets_under_50m: Whether corporation has gross assets under $50M (for QSBS)
        acquired_at_issuance: Whether stock was acquired at original issuance (for QSBS)
        section_83b_election: Whether a Section 83(b) election was made
        section_83b_election_date: Date the 83(b) election was filed
        disposition_type: For ISOs, 'qualifying' or 'disqualifying' disposition

    Returns:
        EquityCalculationResult with all tax calculations

    Raises:
        ValueError: If equity type is unsupported or calculation fails
    """
    # Determine tax year from sale date
    tax_year = get_tax_year(scenario.exercise.sale_date)

    # Get FMV values (use provided values or defaults)
    fmv_at_exercise = (
        scenario.exercise.fmv_at_exercise
        if scenario.exercise.fmv_at_exercise is not None
        else scenario.equity.fmv_at_grant
    )
    fmv_at_sale = (
        scenario.exercise.fmv_at_sale
        if scenario.exercise.fmv_at_sale is not None
        else scenario.equity.fmv_at_grant
    )

    # Select appropriate calculator based on equity type
    if scenario.equity.equity_type == "ISO":
        calculator = ISOCalculator()
        return calculator.calculate_taxes(
            grant_date=scenario.equity.grant_date,
            shares_granted=scenario.equity.shares_granted,
            strike_price=scenario.equity.strike_price,
            fmv_at_grant=scenario.equity.fmv_at_grant,
            vesting_start=scenario.vesting.start_date,
            vesting_years=scenario.vesting.period_years,
            cliff_years=scenario.vesting.cliff_years,
            vesting_frequency=scenario.vesting.frequency,
            exercise_date=scenario.exercise.exercise_date,
            shares_to_exercise=scenario.exercise.shares_to_exercise,
            sale_date=scenario.exercise.sale_date,
            shares_to_sell=scenario.exercise.shares_to_sell,
            fmv_at_exercise=fmv_at_exercise,
            fmv_at_sale=fmv_at_sale,
            annual_income=scenario.personal.annual_income,
            deductions=scenario.personal.deductions,
            filing_status=scenario.personal.filing_status,
            tax_year=tax_year,
            disposition_type=disposition_type,
            is_c_corp=is_c_corp,
            gross_assets_under_50m=gross_assets_under_50m,
            acquired_at_issuance=acquired_at_issuance,
            section_83b_election=section_83b_election,
            section_83b_election_date=section_83b_election_date,
        )
    elif scenario.equity.equity_type == "NSO":
        calculator = NSOCalculator()
        return calculator.calculate_taxes(
            grant_date=scenario.equity.grant_date,
            shares_granted=scenario.equity.shares_granted,
            strike_price=scenario.equity.strike_price,
            fmv_at_grant=scenario.equity.fmv_at_grant,
            vesting_start=scenario.vesting.start_date,
            vesting_years=scenario.vesting.period_years,
            cliff_years=scenario.vesting.cliff_years,
            vesting_frequency=scenario.vesting.frequency,
            exercise_date=scenario.exercise.exercise_date,
            shares_to_exercise=scenario.exercise.shares_to_exercise,
            sale_date=scenario.exercise.sale_date,
            shares_to_sell=scenario.exercise.shares_to_sell,
            fmv_at_exercise=fmv_at_exercise,
            fmv_at_sale=fmv_at_sale,
            annual_income=scenario.personal.annual_income,
            deductions=scenario.personal.deductions,
            filing_status=scenario.personal.filing_status,
            tax_year=tax_year,
        )
    elif scenario.equity.equity_type == "RSU":
        calculator = RSUCalculator()
        return calculator.calculate_taxes(
            grant_date=scenario.equity.grant_date,
            shares_granted=scenario.equity.shares_granted,
            strike_price=0.0,  # RSUs don't have strike price
            fmv_at_grant=scenario.equity.fmv_at_grant,
            vesting_start=scenario.vesting.start_date,
            vesting_years=scenario.vesting.period_years,
            cliff_years=scenario.vesting.cliff_years,
            vesting_frequency=scenario.vesting.frequency,
            exercise_date=scenario.exercise.sale_date,  # RSUs vest at sale date
            shares_to_exercise=0,  # RSUs don't have exercise
            sale_date=scenario.exercise.sale_date,
            shares_to_sell=scenario.exercise.shares_to_sell,
            fmv_at_exercise=fmv_at_sale,  # For RSUs, FMV at vesting = FMV at sale
            fmv_at_sale=fmv_at_sale,
            annual_income=scenario.personal.annual_income,
            deductions=scenario.personal.deductions,
            filing_status=scenario.personal.filing_status,
            tax_year=tax_year,
        )
    else:
        raise ValueError(f"Unsupported equity type: {scenario.equity.equity_type}")


def calculate_multiple_scenarios(
    base_scenario: Scenario,
    future_fmv_scenarios: list[tuple[date, float]],
    # QSBS parameters (optional)
    is_c_corp: bool = False,
    gross_assets_under_50m: bool = False,
    acquired_at_issuance: bool = False,
    section_83b_election: bool = False,
    section_83b_election_date: Optional[date] = None,
    # ISO-specific parameters
    disposition_type: Literal["qualifying", "disqualifying"] = "qualifying",
) -> list[ScenarioResult]:
    """Calculate multiple scenarios with different FMV values and dates.

    Args:
        base_scenario: Base scenario with equity, vesting, and personal info
        future_fmv_scenarios: List of (date, fmv_per_share) tuples for different scenarios
        is_c_corp: Whether the issuer is a C-Corporation (for QSBS)
        gross_assets_under_50m: Whether corporation has gross assets under $50M (for QSBS)
        acquired_at_issuance: Whether stock was acquired at original issuance (for QSBS)
        section_83b_election: Whether a Section 83(b) election was made
        section_83b_election_date: Date the 83(b) election was filed
        disposition_type: For ISOs, 'qualifying' or 'disqualifying' disposition

    Returns:
        List of ScenarioResult objects, one for each future FMV scenario
    """
    results: list[ScenarioResult] = []

    for i, (scenario_date, scenario_fmv) in enumerate(future_fmv_scenarios, start=1):
        # Create a new scenario with updated dates and FMV
        scenario = Scenario(
            equity=base_scenario.equity,
            vesting=base_scenario.vesting,
            exercise=ExerciseScenario(
                exercise_date=scenario_date
                if base_scenario.equity.equity_type != "RSU"
                else base_scenario.exercise.exercise_date,
                shares_to_exercise=base_scenario.exercise.shares_to_exercise,
                sale_date=scenario_date,
                shares_to_sell=base_scenario.exercise.shares_to_sell,
                fmv_at_exercise=scenario_fmv,
                fmv_at_sale=scenario_fmv,
            ),
            personal=base_scenario.personal,
        )

        try:
            calculation_result = calculate_scenario(
                scenario,
                is_c_corp=is_c_corp,
                gross_assets_under_50m=gross_assets_under_50m,
                acquired_at_issuance=acquired_at_issuance,
                section_83b_election=section_83b_election,
                section_83b_election_date=section_83b_election_date,
                disposition_type=disposition_type,
            )

            # Calculate AMT crossover point for ISOs
            amt_crossover = None
            if base_scenario.equity.equity_type == "ISO":
                try:
                    salt_paid = (
                        scenario.personal.salt_deduction
                        if scenario.personal.salt_deduction is not None
                        else 0.0
                    )
                    crossover_result = calculate_amt_crossover_point(
                        annual_income=scenario.personal.annual_income,
                        deductions_amount=scenario.personal.deductions,
                        salt_paid=salt_paid,
                        filing_status=scenario.personal.filing_status,
                        tax_year=get_tax_year(scenario_date),
                    )
                    amt_crossover = crossover_result.max_iso_spread
                except Exception:
                    # AMT crossover calculation may fail in some edge cases
                    pass

            results.append(
                ScenarioResult(
                    scenario_name=f"Scenario {i}",
                    fmv_date=scenario_date,
                    fmv_per_share=scenario_fmv,
                    calculation_result=calculation_result,
                    amt_crossover=amt_crossover,
                )
            )
        except Exception as e:
            results.append(
                ScenarioResult(
                    scenario_name=f"Scenario {i}",
                    fmv_date=scenario_date,
                    fmv_per_share=scenario_fmv,
                    error=str(e),
                )
            )

    return results


def compare_scenarios(scenario_results: list[ScenarioResult]) -> dict:
    """Compare multiple scenario results and provide insights.

    Args:
        scenario_results: List of scenario results to compare

    Returns:
        Dictionary with comparison metrics and insights
    """
    if not scenario_results:
        return {"error": "No scenarios to compare"}

    # Filter out scenarios with errors
    valid_results = [r for r in scenario_results if r.calculation_result is not None]

    if not valid_results:
        return {"error": "No valid scenarios to compare"}

    # Find best and worst scenarios by net proceeds
    best_scenario = max(valid_results, key=lambda r: r.calculation_result.net_proceeds)
    worst_scenario = min(valid_results, key=lambda r: r.calculation_result.net_proceeds)

    # Calculate statistics
    net_proceeds_list = [r.calculation_result.net_proceeds for r in valid_results]
    avg_net_proceeds = sum(net_proceeds_list) / len(net_proceeds_list)

    total_taxes_list = [r.calculation_result.total_tax_liability for r in valid_results]
    avg_total_taxes = sum(total_taxes_list) / len(total_taxes_list)

    return {
        "num_scenarios": len(valid_results),
        "best_scenario": {
            "name": best_scenario.scenario_name,
            "fmv": best_scenario.fmv_per_share,
            "net_proceeds": best_scenario.calculation_result.net_proceeds,
            "total_taxes": best_scenario.calculation_result.total_tax_liability,
        },
        "worst_scenario": {
            "name": worst_scenario.scenario_name,
            "fmv": worst_scenario.fmv_per_share,
            "net_proceeds": worst_scenario.calculation_result.net_proceeds,
            "total_taxes": worst_scenario.calculation_result.total_tax_liability,
        },
        "average_net_proceeds": avg_net_proceeds,
        "average_total_taxes": avg_total_taxes,
        "range_net_proceeds": max(net_proceeds_list) - min(net_proceeds_list),
    }
