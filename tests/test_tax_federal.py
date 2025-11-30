"""Tests for federal tax calculations."""

import pytest

from financial_calculator.tax.federal import calculate_capital_gains_tax, calculate_ordinary_income_tax


class TestOrdinaryIncomeTax:
    """Tests for ordinary income tax calculations."""

    def test_single_10_percent_bracket(self):
        """Test tax calculation in 10% bracket."""
        tax = calculate_ordinary_income_tax(5000, "Single", 2023)
        # 10% of $5,000 = $500
        assert tax == pytest.approx(500.0, abs=0.01)

    def test_single_12_percent_bracket(self):
        """Test tax calculation spanning 10% and 12% brackets."""
        tax = calculate_ordinary_income_tax(25000, "Single", 2023)
        # 10% of $11,000 = $1,100
        # 12% of ($25,000 - $11,000) = $1,680
        # Total = $2,780
        assert tax == pytest.approx(2780.0, abs=0.01)

    def test_married_joint_brackets(self):
        """Test tax calculation for married filing jointly."""
        tax = calculate_ordinary_income_tax(50000, "MarriedFilingJointly", 2023)
        # Should use married brackets (wider brackets)
        assert tax > 0
        assert tax < 50000  # Tax should be less than income

    def test_zero_income(self):
        """Test tax calculation with zero income."""
        tax = calculate_ordinary_income_tax(0, "Single", 2023)
        assert tax == 0.0

    def test_negative_income(self):
        """Test that negative income returns zero tax."""
        tax = calculate_ordinary_income_tax(-1000, "Single", 2023)
        assert tax == 0.0


class TestCapitalGainsTax:
    """Tests for capital gains tax calculations."""

    def test_short_term_capital_gains(self):
        """Test that short-term gains are taxed as ordinary income."""
        # Short-term gains use ordinary income brackets
        tax = calculate_capital_gains_tax(
            10000, 0, "Single", 2023, is_long_term=False
        )
        # Should be taxed at ordinary income rates
        assert tax > 0
        assert tax < 10000

    def test_long_term_capital_gains_0_percent(self):
        """Test long-term gains in 0% bracket."""
        # For 2023, 0% LTCG bracket for single: up to $44,625
        tax = calculate_capital_gains_tax(
            30000, 0, "Single", 2023, is_long_term=True
        )
        # Should be 0% for income in this range
        assert tax == pytest.approx(0.0, abs=0.01)

    def test_long_term_capital_gains_15_percent(self):
        """Test long-term gains in 15% bracket."""
        # For 2023, 15% LTCG bracket for single: $44,625 - $492,300
        # Use income that puts us in 15% bracket
        tax = calculate_capital_gains_tax(
            50000, 50000, "Single", 2023, is_long_term=True
        )
        # Should be 15% of gains above the 0% threshold
        assert tax > 0

    def test_zero_capital_gains(self):
        """Test tax calculation with zero capital gains."""
        tax = calculate_capital_gains_tax(0, 0, "Single", 2023, is_long_term=True)
        assert tax == 0.0

    def test_capital_gains_with_ordinary_income(self):
        """Test capital gains tax when there's also ordinary income."""
        # Ordinary income pushes capital gains into higher bracket
        tax = calculate_capital_gains_tax(
            100000, 100000, "Single", 2023, is_long_term=True
        )
        # Should account for ordinary income in bracket calculation
        assert tax > 0

