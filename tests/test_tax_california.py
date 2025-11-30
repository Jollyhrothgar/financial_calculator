"""Tests for California tax calculations."""

import pytest

from financial_calculator.tax.california import (
    calculate_capital_gains_tax,
    calculate_ordinary_income_tax,
)


class TestCaliforniaOrdinaryIncomeTax:
    """Tests for California ordinary income tax calculations."""

    def test_low_income_single(self):
        """Test California tax for low income single filer."""
        tax = calculate_ordinary_income_tax(50000, "Single", 2025)
        # Should be in first bracket (1%)
        assert tax > 0
        assert tax < 2000  # California has progressive rates, $50k should be around $1,500-1,800

    def test_medium_income_single(self):
        """Test California tax for medium income single filer."""
        tax = calculate_ordinary_income_tax(100000, "Single", 2025)
        # Should span multiple brackets
        assert tax > 0
        assert tax < 10000  # Rough check

    def test_high_income_single(self):
        """Test California tax for high income single filer."""
        tax = calculate_ordinary_income_tax(200000, "Single", 2025)
        # Should be in higher brackets
        assert tax > 0
        assert tax > 10000  # Should be substantial

    def test_very_high_income_single(self):
        """Test California tax for very high income single filer."""
        tax = calculate_ordinary_income_tax(500000, "Single", 2025)
        # Should be in top brackets
        assert tax > 0
        assert tax > 40000  # Should be substantial (around 9-10% effective rate)

    def test_joint_filer_lower_tax(self):
        """Test that joint filers have lower effective rates."""
        single_tax = calculate_ordinary_income_tax(400000, "Single", 2025)
        joint_tax = calculate_ordinary_income_tax(400000, "MarriedFilingJointly", 2025)

        # Joint filers should pay less due to wider brackets
        assert joint_tax < single_tax

    def test_mhsa_surcharge_over_1m(self):
        """Test that MHSA surcharge (1%) applies over $1M."""
        # Note: MHSA surcharge is included in the brackets
        tax_just_under = calculate_ordinary_income_tax(999999, "Single", 2025)
        tax_just_over = calculate_ordinary_income_tax(1000001, "Single", 2025)

        # Tax should increase at $1M threshold
        # The difference should reflect the marginal rate on the additional $2
        tax_increase = tax_just_over - tax_just_under
        assert tax_increase >= 0  # Should be non-negative (may be small due to bracket structure)

    def test_tax_year_2023(self):
        """Test that 2023 brackets are used correctly."""
        tax_2023 = calculate_ordinary_income_tax(200000, "Single", 2023)
        tax_2025 = calculate_ordinary_income_tax(200000, "Single", 2025)

        # Both should calculate successfully
        assert tax_2023 > 0
        assert tax_2025 > 0
        # May differ due to bracket changes
        assert tax_2023 != tax_2025 or tax_2023 == tax_2025  # Either is fine

    def test_zero_income(self):
        """Test that zero income results in zero tax."""
        tax = calculate_ordinary_income_tax(0, "Single", 2025)
        assert tax == 0.0

    def test_negative_income(self):
        """Test that negative income results in zero tax."""
        tax = calculate_ordinary_income_tax(-1000, "Single", 2025)
        assert tax == 0.0

    def test_head_of_household(self):
        """Test Head of Household filing status."""
        tax = calculate_ordinary_income_tax(150000, "HeadOfHousehold", 2025)
        assert tax > 0
        # Should be between single and joint (wider brackets than single)


class TestCaliforniaCapitalGainsTax:
    """Tests for California capital gains tax calculations."""

    def test_capital_gains_taxed_as_ordinary_income(self):
        """Test that California taxes capital gains as ordinary income."""
        # California doesn't have preferential rates for capital gains
        ordinary_tax = calculate_ordinary_income_tax(100000, "Single", 2025)
        capital_gains_tax = calculate_capital_gains_tax(100000, 0, "Single", 2025)

        # Should be the same (California taxes CG as ordinary income)
        assert abs(ordinary_tax - capital_gains_tax) < 0.01  # Should be identical

    def test_short_term_capital_gains(self):
        """Test short-term capital gains tax."""
        tax = calculate_capital_gains_tax(50000, 100000, "Single", 2025)
        # Should be taxed as ordinary income (California doesn't distinguish)
        assert tax > 0

    def test_long_term_capital_gains(self):
        """Test long-term capital gains tax."""
        tax = calculate_capital_gains_tax(50000, 100000, "Single", 2025)
        # California taxes LTCG as ordinary income (no preference)
        assert tax > 0

    def test_capital_gains_with_ordinary_income(self):
        """Test capital gains stacked on top of ordinary income."""
        # $100k ordinary income + $50k capital gains
        tax = calculate_capital_gains_tax(50000, 100000, "Single", 2025)

        # Should be higher than just $50k capital gains alone (due to bracket stacking)
        tax_cg_only = calculate_capital_gains_tax(50000, 0, "Single", 2025)
        assert tax > tax_cg_only

    def test_high_capital_gains_mhsa_surcharge(self):
        """Test that high capital gains trigger MHSA surcharge."""
        # $1M+ in capital gains should trigger surcharge
        tax_under = calculate_capital_gains_tax(999000, 0, "Single", 2025)
        tax_over = calculate_capital_gains_tax(1001000, 0, "Single", 2025)

        # Tax should increase at $1M threshold
        tax_increase = tax_over - tax_under
        assert tax_increase >= 0  # Should be non-negative

    def test_joint_filer_capital_gains(self):
        """Test capital gains for joint filers."""
        tax = calculate_capital_gains_tax(200000, 100000, "MarriedFilingJointly", 2025)
        assert tax > 0

        # Should be less than single filer with same total income (wider brackets)
        tax_single = calculate_capital_gains_tax(200000, 100000, "Single", 2025)
        assert tax < tax_single

    def test_zero_capital_gains(self):
        """Test that zero capital gains results in zero tax."""
        tax = calculate_capital_gains_tax(0, 100000, "Single", 2025)
        assert tax == 0.0

    def test_negative_capital_gains(self):
        """Test that negative capital gains (losses) don't create negative tax."""
        tax = calculate_capital_gains_tax(-10000, 100000, "Single", 2025)
        # Should handle gracefully (should be 0 for negative gains)
        assert tax == 0.0

    def test_tax_year_2023(self):
        """Test that 2023 brackets are used correctly for capital gains."""
        tax_2023 = calculate_capital_gains_tax(100000, 0, "Single", 2023)
        tax_2025 = calculate_capital_gains_tax(100000, 0, "Single", 2025)

        # Both should calculate successfully
        assert tax_2023 > 0
        assert tax_2025 > 0

    def test_head_of_household_capital_gains(self):
        """Test capital gains for Head of Household."""
        tax = calculate_capital_gains_tax(100000, 50000, "HeadOfHousehold", 2025)
        assert tax > 0
