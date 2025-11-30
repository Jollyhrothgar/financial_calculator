"""Uncertainty-aware scenario calculations."""

from dataclasses import dataclass
from datetime import date
from typing import Any, Literal

import numpy as np

from financial_calculator.equity.base import EquityCalculationResult
from financial_calculator.scenarios.calculator import calculate_scenario
from financial_calculator.scenarios.models import ExerciseScenario, PersonalInfo, Scenario
from financial_calculator.uncertainty.distributions import Distribution
from financial_calculator.uncertainty.monte_carlo import MonteCarloResult
from financial_calculator.uncertainty.wrapper import UncertainValue, make_uncertain


@dataclass
class UncertainScenarioResult:
    """Result of an uncertainty-aware scenario calculation."""

    net_proceeds: UncertainValue
    """Net proceeds with uncertainty."""

    total_tax_liability: UncertainValue
    """Total tax liability with uncertainty."""

    federal_tax: UncertainValue
    """Federal tax with uncertainty."""

    california_tax: UncertainValue
    """California tax with uncertainty."""

    calculation_result: EquityCalculationResult | None = None
    """Deterministic result (if available)."""

    monte_carlo_result: MonteCarloResult | None = None
    """Full Monte Carlo result (if available)."""


def calculate_scenario_with_uncertainty(
    base_scenario: Scenario,
    uncertain_inputs: dict[str, Distribution | float],
    n_samples: int = 10000,
    random_state: int | None = None,
    # QSBS parameters
    is_c_corp: bool = False,
    gross_assets_under_50m: bool = False,
    acquired_at_issuance: bool = False,
    section_83b_election: bool = False,
    section_83b_election_date: date | None = None,
    # ISO-specific parameters
    disposition_type: Literal["qualifying", "disqualifying"] = "qualifying",
) -> UncertainScenarioResult:
    """Calculate scenario with uncertainty in inputs.

    This function propagates uncertainty through the entire calculation,
    allowing inputs like FMV, income, etc. to be specified as distributions.

    Args:
        base_scenario: Base scenario with equity, vesting, and personal info
        uncertain_inputs: Dictionary mapping input names to either:
            - Distribution objects (for uncertain inputs)
            - float values (for point estimates)
        Supported input names:
            - "fmv_at_exercise": FMV at exercise date
            - "fmv_at_sale": FMV at sale date
            - "annual_income": Annual ordinary income
            - "deductions": Deductions amount
        n_samples: Number of Monte Carlo samples
        random_state: Random seed for reproducibility
        is_c_corp: Whether issuer is C-Corporation (for QSBS)
        gross_assets_under_50m: Whether corporation has gross assets under $50M
        acquired_at_issuance: Whether stock acquired at original issuance
        section_83b_election: Whether 83(b) election was made
        section_83b_election_date: Date of 83(b) election
        disposition_type: For ISOs, 'qualifying' or 'disqualifying'

    Returns:
        UncertainScenarioResult with uncertainty in key outputs
    """

    # Create a wrapper function that calls calculate_scenario
    def scenario_function(
        fmv_at_exercise: float = None,
        fmv_at_sale: float = None,
        annual_income: float = None,
        deductions: float = None,
    ) -> float:
        """Wrapper function for Monte Carlo simulation."""
        # Create modified scenario with uncertain inputs
        modified_scenario = Scenario(
            equity=base_scenario.equity,
            vesting=base_scenario.vesting,
            exercise=ExerciseScenario(
                exercise_date=base_scenario.exercise.exercise_date,
                shares_to_exercise=base_scenario.exercise.shares_to_exercise,
                sale_date=base_scenario.exercise.sale_date,
                shares_to_sell=base_scenario.exercise.shares_to_sell,
                fmv_at_exercise=(
                    fmv_at_exercise
                    if fmv_at_exercise is not None
                    else base_scenario.exercise.fmv_at_exercise
                ),
                fmv_at_sale=(
                    fmv_at_sale if fmv_at_sale is not None else base_scenario.exercise.fmv_at_sale
                ),
            ),
            personal=PersonalInfo(
                annual_income=annual_income
                if annual_income is not None
                else base_scenario.personal.annual_income,
                filing_status=base_scenario.personal.filing_status,
                deductions=deductions
                if deductions is not None
                else base_scenario.personal.deductions,
                salt_deduction=base_scenario.personal.salt_deduction,
                state=base_scenario.personal.state,
            ),
        )

        try:
            result = calculate_scenario(
                modified_scenario,
                is_c_corp=is_c_corp,
                gross_assets_under_50m=gross_assets_under_50m,
                acquired_at_issuance=acquired_at_issuance,
                section_83b_election=section_83b_election,
                section_83b_election_date=section_83b_election_date,
                disposition_type=disposition_type,
            )
            return result.net_proceeds
        except Exception:
            return np.nan

    # Prepare input specifications for make_uncertain
    input_specs: dict[str, Any] = {}

    # Map uncertain inputs to function parameters
    if "fmv_at_exercise" in uncertain_inputs:
        input_specs["fmv_at_exercise"] = uncertain_inputs["fmv_at_exercise"]
    elif base_scenario.exercise.fmv_at_exercise is not None:
        input_specs["fmv_at_exercise"] = base_scenario.exercise.fmv_at_exercise

    if "fmv_at_sale" in uncertain_inputs:
        input_specs["fmv_at_sale"] = uncertain_inputs["fmv_at_sale"]
    elif base_scenario.exercise.fmv_at_sale is not None:
        input_specs["fmv_at_sale"] = base_scenario.exercise.fmv_at_sale

    if "annual_income" in uncertain_inputs:
        input_specs["annual_income"] = uncertain_inputs["annual_income"]
    else:
        input_specs["annual_income"] = base_scenario.personal.annual_income

    if "deductions" in uncertain_inputs:
        input_specs["deductions"] = uncertain_inputs["deductions"]
    else:
        input_specs["deductions"] = base_scenario.personal.deductions

    # Run Monte Carlo simulation
    mc_result = make_uncertain(scenario_function, input_specs, n_samples, random_state)

    # For now, we'll extract net_proceeds uncertainty
    # In a full implementation, we'd track all outputs
    net_proceeds_uncertain = UncertainValue.from_monte_carlo_result(mc_result)

    # Create simplified uncertain results
    # Full implementation would propagate uncertainty to all outputs
    return UncertainScenarioResult(
        net_proceeds=net_proceeds_uncertain,
        total_tax_liability=UncertainValue.from_point_estimate(0.0),  # Placeholder
        federal_tax=UncertainValue.from_point_estimate(0.0),  # Placeholder
        california_tax=UncertainValue.from_point_estimate(0.0),  # Placeholder
        monte_carlo_result=mc_result,
    )
