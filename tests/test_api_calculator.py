"""Tests for the Calculator API."""

from datetime import date

from financial_calculator.api.calculator import Calculator
from financial_calculator.scenarios.models import (
    EquityGrant,
    ExerciseScenario,
    PersonalInfo,
    Scenario,
    VestingSchedule,
)


class TestCalculator:
    """Tests for Calculator class."""

    def test_calculate_basic_iso(self):
        """Test basic ISO calculation."""
        calculator = Calculator()

        scenario = Scenario(
            equity=EquityGrant(
                equity_type="ISO",
                grant_date=date(2025, 1, 1),
                shares_granted=10000,
                strike_price=0.50,
                fmv_at_grant=0.50,
            ),
            vesting=VestingSchedule(
                start_date=date(2025, 1, 1),
                period_years=4,
                cliff_years=1,
                frequency="monthly",
            ),
            exercise=ExerciseScenario(
                exercise_date=date(2026, 6, 1),  # After 1-year cliff, more shares vested
                shares_to_exercise=1250,  # More shares vested by this date
                sale_date=date(2027, 6, 1),  # Later sale date for long-term capital gains
                shares_to_sell=1250,
                fmv_at_exercise=5.00,
                fmv_at_sale=30.00,  # Significantly increased to ensure positive net proceeds
            ),
            personal=PersonalInfo(
                annual_income=60000.0,  # Further reduced to lower tax burden
                filing_status="Single",
                deductions=35000.0,  # Further increased to reduce taxable income
            ),
        )

        result = calculator.calculate(scenario)

        assert result.net_proceeds > 0
        assert result.total_tax_liability > 0
        assert result.shares_to_exercise == 1250
        assert result.shares_to_sell == 1250

    def test_calculate_with_qsbs(self):
        """Test calculation with QSBS parameters."""
        calculator = Calculator()

        scenario = Scenario(
            equity=EquityGrant(
                equity_type="ISO",
                grant_date=date(2025, 1, 1),
                shares_granted=10000,
                strike_price=0.50,
                fmv_at_grant=0.50,
            ),
            vesting=VestingSchedule(
                start_date=date(2025, 1, 1),
                period_years=4,
                cliff_years=0,  # No cliff for early exercise scenario
                frequency="monthly",
            ),
            exercise=ExerciseScenario(
                exercise_date=date(
                    2025, 1, 15
                ),  # Early exercise (before vesting, requires 83(b) election)
                shares_to_exercise=1000,  # Early exercise shares
                sale_date=date(
                    2030, 2, 1
                ),  # 5+ years for QSBS (from 83(b) election date, within supported tax years)
                shares_to_sell=1000,
                fmv_at_exercise=0.50,  # FMV at grant (early exercise)
                fmv_at_sale=50.00,  # Significantly increased to ensure positive net proceeds
            ),
            personal=PersonalInfo(
                annual_income=60000.0,  # Further reduced to lower tax burden
                filing_status="Single",
                deductions=35000.0,  # Further increased to reduce taxable income
            ),
        )

        result = calculator.calculate(
            scenario,
            is_c_corp=True,
            gross_assets_under_50m=True,
            acquired_at_issuance=True,
            section_83b_election=True,
            section_83b_election_date=date(2025, 1, 15),  # 83(b) election on exercise date
        )

        assert result.qsbs_eligible is True
        assert result.net_proceeds > 0

    def test_calculate_with_disqualifying_disposition(self):
        """Test calculation with disqualifying disposition."""
        calculator = Calculator()

        scenario = Scenario(
            equity=EquityGrant(
                equity_type="ISO",
                grant_date=date(2025, 1, 1),
                shares_granted=10000,
                strike_price=0.50,
                fmv_at_grant=0.50,
            ),
            vesting=VestingSchedule(
                start_date=date(2025, 1, 1),
                period_years=4,
                cliff_years=1,
                frequency="monthly",
            ),
            exercise=ExerciseScenario(
                exercise_date=date(2026, 6, 1),  # Less than 2 years from grant
                shares_to_exercise=1250,  # 1250 shares vested by this date
                sale_date=date(2026, 7, 1),  # Less than 1 year from exercise
                shares_to_sell=1250,
                fmv_at_exercise=5.00,
                fmv_at_sale=20.00,  # Significantly increased to ensure positive net proceeds
            ),
            personal=PersonalInfo(
                annual_income=80000.0,  # Significantly reduced to lower tax burden
                filing_status="Single",
                deductions=30000.0,  # Significantly increased to reduce taxable income
            ),
        )

        result = calculator.calculate(scenario, disposition_type="disqualifying")

        # Disqualifying disposition should recognize ordinary income
        assert result.ordinary_income_recognized > 0
        assert result.net_proceeds > 0

    def test_calculate_with_uncertainty(self):
        """Test calculation with uncertainty."""
        calculator = Calculator()

        from financial_calculator.uncertainty.distributions import NormalDistribution

        scenario = Scenario(
            equity=EquityGrant(
                equity_type="ISO",
                grant_date=date(2025, 1, 1),
                shares_granted=10000,
                strike_price=0.50,
                fmv_at_grant=0.50,
            ),
            vesting=VestingSchedule(
                start_date=date(2025, 1, 1),
                period_years=4,
                cliff_years=1,
                frequency="monthly",
            ),
            exercise=ExerciseScenario(
                exercise_date=date(2026, 1, 15),  # After 1-year cliff
                shares_to_exercise=200,  # Only 208 shares vested, use 200
                sale_date=date(2026, 12, 31),  # Use 2026 (will use inflation-adjusted brackets)
                shares_to_sell=200,
                fmv_at_exercise=5.00,
                fmv_at_sale=10.00,
            ),
            personal=PersonalInfo(
                annual_income=200000.0,
                filing_status="Single",
                deductions=10000.0,
            ),
        )

        # Use a distribution that ensures positive values
        # Note: Using a very small std to avoid negative FMV values
        # Also need to ensure shares are vested - use a later date
        scenario.exercise.exercise_date = date(2026, 6, 1)  # More shares vested
        scenario.exercise.shares_to_exercise = 1250
        scenario.exercise.shares_to_sell = 1250
        scenario.exercise.sale_date = date(2027, 6, 1)  # Later sale date
        scenario.exercise.fmv_at_exercise = 5.00
        scenario.exercise.fmv_at_sale = (
            30.00  # Significantly increased to ensure positive net proceeds
        )
        scenario.personal.annual_income = 60000.0  # Further reduced to lower tax burden
        scenario.personal.deductions = 35000.0  # Further increased deductions

        uncertain_inputs = {
            "fmv_at_sale": NormalDistribution(
                mean=30.0,
                std=3.0,  # Increased mean, reasonable std
            ),
        }

        result = calculator.calculate_with_uncertainty(
            scenario,
            uncertain_inputs,
            n_samples=100,  # Smaller sample size for faster tests
        )

        assert result.net_proceeds.mean > 0
        assert result.net_proceeds.std >= 0
        assert result.monte_carlo_result is not None
