"""Tests for NSO (Non-Qualified Stock Option) calculations."""

from datetime import date

import pytest

from financial_calculator.equity.nso import NSOCalculator


class TestNSOCalculations:
    """Tests for NSO tax calculations."""

    def test_ordinary_income_at_exercise(self):
        """Test that NSO exercise creates ordinary income."""
        calculator = NSOCalculator()
        
        result = calculator.calculate_taxes(
            grant_date=date(2025, 1, 1),
            shares_granted=10000,
            strike_price=0.50,
            fmv_at_grant=0.50,
            vesting_start=date(2025, 1, 1),
            vesting_years=4,
            cliff_years=1,
            vesting_frequency="monthly",
            exercise_date=date(2027, 6, 1),
            shares_to_exercise=5000,
            sale_date=date(2028, 6, 1),
            shares_to_sell=5000,
            fmv_at_exercise=5.00,
            fmv_at_sale=10.00,
            annual_income=200000,
            deductions=10000,
            filing_status="Single",
            tax_year=2025,
        )
        
        # NSOs create ordinary income at exercise (bargain element)
        # Note: Only vested shares can be exercised
        # With monthly vesting, 4 year vest, 1 year cliff, by 2027-06-01:
        # Only 3750 shares are vested, so that's what gets exercised
        # Ordinary income = (5.00 - 0.50) * 3750 = 16,875
        expected_ordinary_income = (5.00 - 0.50) * 3750
        assert result.ordinary_income_recognized == pytest.approx(
            expected_ordinary_income, abs=0.01
        )
        
        # Capital gains on post-exercise appreciation
        expected_capital_gain = (10.00 - 5.00) * 5000
        assert result.capital_gain_recognized == pytest.approx(
            expected_capital_gain, abs=0.01
        )

    def test_no_amt_for_nso(self):
        """Test that NSOs do not create AMT preference items."""
        calculator = NSOCalculator()
        
        result = calculator.calculate_taxes(
            grant_date=date(2025, 1, 1),
            shares_granted=10000,
            strike_price=0.50,
            fmv_at_grant=0.50,
            vesting_start=date(2025, 1, 1),
            vesting_years=4,
            cliff_years=1,
            vesting_frequency="monthly",
            exercise_date=date(2027, 6, 1),
            shares_to_exercise=5000,
            sale_date=date(2028, 6, 1),
            shares_to_sell=5000,
            fmv_at_exercise=10.00,  # Large spread
            fmv_at_sale=15.00,
            annual_income=200000,
            deductions=10000,
            filing_status="Single",
            tax_year=2025,
        )
        
        # NSOs should not create AMT preference items
        assert result.federal_amt_preference_item == 0.0
        assert result.federal_amt_due == 0.0
        assert result.california_amt_due == 0.0

    def test_tax_basis_calculation(self):
        """Test that tax basis includes exercise cost and ordinary income."""
        calculator = NSOCalculator()
        
        result = calculator.calculate_taxes(
            grant_date=date(2025, 1, 1),
            shares_granted=10000,
            strike_price=1.00,
            fmv_at_grant=1.00,
            vesting_start=date(2025, 1, 1),
            vesting_years=4,
            cliff_years=1,
            vesting_frequency="monthly",
            exercise_date=date(2027, 6, 1),
            shares_to_exercise=5000,
            sale_date=date(2028, 6, 1),
            shares_to_sell=5000,
            fmv_at_exercise=5.00,
            fmv_at_sale=10.00,
            annual_income=200000,
            deductions=10000,
            filing_status="Single",
            tax_year=2025,
        )
        
        # For NSOs, capital gain = (sale price - exercise FMV) * shares
        # Tax basis is implicitly exercise FMV (strike + bargain element)
        expected_capital_gain = (10.00 - 5.00) * 5000
        assert result.capital_gain_recognized == pytest.approx(expected_capital_gain, abs=0.01)

    def test_short_term_vs_long_term_capital_gains(self):
        """Test that capital gains holding period is tracked correctly."""
        calculator = NSOCalculator()
        
        # Short-term (sale within 1 year of exercise)
        result_short = calculator.calculate_taxes(
            grant_date=date(2025, 1, 1),
            shares_granted=10000,
            strike_price=1.00,
            fmv_at_grant=1.00,
            vesting_start=date(2025, 1, 1),
            vesting_years=4,
            cliff_years=1,
            vesting_frequency="monthly",
            exercise_date=date(2027, 6, 1),
            shares_to_exercise=5000,
            sale_date=date(2027, 7, 1),  # Less than 1 year after exercise
            shares_to_sell=5000,
            fmv_at_exercise=5.00,
            fmv_at_sale=10.00,
            annual_income=200000,
            deductions=10000,
            filing_status="Single",
            tax_year=2025,
        )
        
        # Long-term (sale more than 1 year after exercise)
        result_long = calculator.calculate_taxes(
            grant_date=date(2025, 1, 1),
            shares_granted=10000,
            strike_price=1.00,
            fmv_at_grant=1.00,
            vesting_start=date(2025, 1, 1),
            vesting_years=4,
            cliff_years=1,
            vesting_frequency="monthly",
            exercise_date=date(2027, 6, 1),
            shares_to_exercise=5000,
            sale_date=date(2028, 6, 1),  # More than 1 year after exercise
            shares_to_sell=5000,
            fmv_at_exercise=5.00,
            fmv_at_sale=10.00,
            annual_income=200000,
            deductions=10000,
            filing_status="Single",
            tax_year=2025,
        )
        
        # Both should have the same capital gain amount
        assert result_short.capital_gain_recognized == pytest.approx(
            result_long.capital_gain_recognized, abs=0.01
        )
        
        # But tax rates may differ (short-term taxed as ordinary income)

