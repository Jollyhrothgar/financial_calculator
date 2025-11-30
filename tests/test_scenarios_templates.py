"""Tests for scenario templates."""

from datetime import date

from financial_calculator.scenarios.templates import (
    create_cashless_trap_template,
    create_conservative_vest_template,
    create_early_bird_template,
)


class TestEarlyBirdTemplate:
    """Tests for create_early_bird_template."""

    def test_create_early_bird_template(self):
        """Test creating early bird template."""
        scenario = create_early_bird_template(
            grant_date=date(2025, 1, 1),
            shares_granted=10000,
            strike_price=0.50,
            fmv_at_grant=0.50,
            vesting_years=4,
            cliff_years=1,
            annual_income=200000.0,
            filing_status="Single",
            deductions=10000.0,
            sale_date=date(2030, 1, 1),
            fmv_at_sale=20.00,
        )

        assert scenario.equity.equity_type == "ISO"
        assert scenario.equity.grant_date == date(2025, 1, 1)
        assert scenario.exercise.exercise_date == date(2025, 1, 1)  # Early exercise
        assert scenario.exercise.shares_to_exercise == 10000  # All shares
        assert scenario.exercise.fmv_at_exercise == 0.50  # Same as grant FMV
        assert scenario.personal.annual_income == 200000.0

    def test_early_bird_exercise_at_grant(self):
        """Test that early bird exercises at grant date."""
        scenario = create_early_bird_template(
            grant_date=date(2025, 6, 15),
            shares_granted=5000,
            strike_price=1.00,
            fmv_at_grant=1.00,
            vesting_years=4,
            cliff_years=1,
            annual_income=150000.0,
            filing_status="MarriedFilingJointly",
            deductions=20000.0,
            sale_date=date(2030, 6, 15),
            fmv_at_sale=15.00,
        )

        assert scenario.exercise.exercise_date == date(2025, 6, 15)
        assert scenario.exercise.exercise_date == scenario.equity.grant_date


class TestConservativeVestTemplate:
    """Tests for create_conservative_vest_template."""

    def test_create_conservative_vest_template(self):
        """Test creating conservative vest template."""
        scenario = create_conservative_vest_template(
            grant_date=date(2025, 1, 1),
            shares_granted=10000,
            strike_price=0.50,
            fmv_at_grant=0.50,
            vesting_years=4,
            cliff_years=1,
            annual_income=200000.0,
            filing_status="Single",
            deductions=10000.0,
            exercise_date=date(2029, 1, 1),  # After full vesting
            sale_date=date(2030, 1, 1),
            fmv_at_exercise=5.00,
            fmv_at_sale=10.00,
            shares_to_exercise=5000,
            shares_to_sell=5000,
        )

        assert scenario.equity.equity_type == "ISO"
        assert scenario.exercise.exercise_date == date(2029, 1, 1)
        assert scenario.exercise.shares_to_exercise == 5000
        assert scenario.exercise.fmv_at_exercise == 5.00

    def test_conservative_vest_custom_shares(self):
        """Test conservative vest with custom share amounts."""
        scenario = create_conservative_vest_template(
            grant_date=date(2025, 1, 1),
            shares_granted=10000,
            strike_price=0.50,
            fmv_at_grant=0.50,
            vesting_years=4,
            cliff_years=1,
            annual_income=200000.0,
            filing_status="Single",
            deductions=10000.0,
            exercise_date=date(2027, 6, 1),
            sale_date=date(2028, 6, 1),
            fmv_at_exercise=5.00,
            fmv_at_sale=10.00,
            shares_to_exercise=2500,
            shares_to_sell=2500,
        )

        assert scenario.exercise.shares_to_exercise == 2500
        assert scenario.exercise.shares_to_sell == 2500


class TestCashlessTrapTemplate:
    """Tests for create_cashless_trap_template."""

    def test_create_cashless_trap_template(self):
        """Test creating cashless trap template."""
        scenario = create_cashless_trap_template(
            grant_date=date(2025, 1, 1),
            shares_granted=10000,
            strike_price=0.50,
            fmv_at_grant=0.50,
            vesting_years=4,
            cliff_years=1,
            annual_income=200000.0,
            filing_status="Single",
            deductions=10000.0,
            exercise_date=date(2027, 6, 1),
            sale_date=date(2027, 6, 1),  # Same day (cashless)
            fmv_at_exercise=5.00,
            fmv_at_sale=5.00,
            shares_to_exercise=5000,
            shares_to_sell=5000,
        )

        assert scenario.equity.equity_type == "NSO"  # Cashless uses NSOs
        assert scenario.exercise.exercise_date == date(2027, 6, 1)
        assert scenario.exercise.sale_date == date(2027, 6, 1)  # Same day
        assert scenario.exercise.fmv_at_exercise == 5.00
        assert scenario.exercise.fmv_at_sale == 5.00

    def test_cashless_trap_same_date(self):
        """Test that cashless trap uses same date for exercise and sale."""
        exercise_date = date(2027, 6, 15)
        scenario = create_cashless_trap_template(
            grant_date=date(2025, 1, 1),
            shares_granted=10000,
            strike_price=0.50,
            fmv_at_grant=0.50,
            vesting_years=4,
            cliff_years=1,
            annual_income=200000.0,
            filing_status="Single",
            deductions=10000.0,
            exercise_date=exercise_date,
            sale_date=exercise_date,  # Same date
            fmv_at_exercise=5.00,
            fmv_at_sale=5.00,
            shares_to_exercise=5000,
            shares_to_sell=5000,
        )

        assert scenario.exercise.exercise_date == exercise_date
        assert scenario.exercise.sale_date == exercise_date
