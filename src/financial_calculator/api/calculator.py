"""Main calculation API for programmatic use."""

from datetime import date
from typing import Literal

from financial_calculator.equity.base import EquityCalculationResult
from financial_calculator.scenarios.calculator import calculate_scenario
from financial_calculator.scenarios.models import Scenario
from financial_calculator.scenarios.uncertainty_calculator import (
    UncertainScenarioResult,
    calculate_scenario_with_uncertainty,
)
from financial_calculator.uncertainty.distributions import Distribution


class Calculator:
    """Main calculator API for programmatic use."""

    def calculate(
        self,
        scenario: Scenario,
        # QSBS parameters
        is_c_corp: bool = False,
        gross_assets_under_50m: bool = False,
        acquired_at_issuance: bool = False,
        section_83b_election: bool = False,
        section_83b_election_date: date | None = None,
        # ISO-specific parameters
        disposition_type: Literal["qualifying", "disqualifying"] = "qualifying",
    ) -> EquityCalculationResult:
        """Calculate tax implications for a scenario.

        Args:
            scenario: Complete scenario with equity, vesting, exercise, and personal info
            is_c_corp: Whether the issuer is a C-Corporation (for QSBS)
            gross_assets_under_50m: Whether corporation has gross assets under $50M (for QSBS)
            acquired_at_issuance: Whether stock was acquired at original issuance (for QSBS)
            section_83b_election: Whether a Section 83(b) election was made
            section_83b_election_date: Date the 83(b) election was filed
            disposition_type: For ISOs, 'qualifying' or 'disqualifying' disposition

        Returns:
            EquityCalculationResult with tax calculations
        """
        return calculate_scenario(
            scenario,
            is_c_corp=is_c_corp,
            gross_assets_under_50m=gross_assets_under_50m,
            acquired_at_issuance=acquired_at_issuance,
            section_83b_election=section_83b_election,
            section_83b_election_date=section_83b_election_date,
            disposition_type=disposition_type,
        )

    def calculate_with_uncertainty(
        self,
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

        Args:
            base_scenario: Base scenario with equity, vesting, and personal info
            uncertain_inputs: Dictionary mapping input names to distributions or point estimates
            n_samples: Number of Monte Carlo samples
            random_state: Random seed for reproducibility
            is_c_corp: Whether the issuer is a C-Corporation (for QSBS)
            gross_assets_under_50m: Whether corporation has gross assets under $50M (for QSBS)
            acquired_at_issuance: Whether stock was acquired at original issuance (for QSBS)
            section_83b_election: Whether a Section 83(b) election was made
            section_83b_election_date: Date the 83(b) election was filed
            disposition_type: For ISOs, 'qualifying' or 'disqualifying' disposition

        Returns:
            UncertainScenarioResult with uncertainty in outputs
        """
        return calculate_scenario_with_uncertainty(
            base_scenario,
            uncertain_inputs,
            n_samples=n_samples,
            random_state=random_state,
            is_c_corp=is_c_corp,
            gross_assets_under_50m=gross_assets_under_50m,
            acquired_at_issuance=acquired_at_issuance,
            section_83b_election=section_83b_election,
            section_83b_election_date=section_83b_election_date,
            disposition_type=disposition_type,
        )
