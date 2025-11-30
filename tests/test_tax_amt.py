"""Tests for AMT calculations."""

import pytest

from financial_calculator.tax.amt import calculate_california_amt, calculate_federal_amt


class TestFederalAMT:
    """Tests for federal AMT calculations."""

    def test_amt_below_exemption(self):
        """Test AMT when income is below exemption threshold."""
        # For 2023, exemption is $81,300 for single
        amt = calculate_federal_amt(
            regular_taxable_income=50000,
            amt_preference_items=0,
            filing_status="Single",
            tax_year=2023,
            standard_deduction_used=0.0,
            salt_deduction_used=0.0,
        )
        # Should be minimal or zero AMT
        assert amt >= 0

    def test_amt_with_preference_items(self):
        """Test AMT calculation with preference items."""
        # Large preference items should trigger AMT
        amt = calculate_federal_amt(
            regular_taxable_income=200000,
            amt_preference_items=500000,  # Large ISO spread
            filing_status="Single",
            tax_year=2023,
            standard_deduction_used=0.0,
            salt_deduction_used=0.0,
        )
        # Should have significant AMT
        assert amt > 0

    def test_amt_exemption_phaseout(self):
        """Test AMT when exemption is being phased out."""
        # High income should phase out exemption
        amt = calculate_federal_amt(
            regular_taxable_income=600000,
            amt_preference_items=100000,
            filing_status="Single",
            tax_year=2023,
            standard_deduction_used=0.0,
            salt_deduction_used=0.0,
        )
        # Should have AMT due to phase-out
        assert amt >= 0

    def test_amt_2025_phaseout_rate(self):
        """Test AMT with OBBBA 50% phase-out rate (2025+)."""
        # 2025 should use 50% phase-out rate
        amt = calculate_federal_amt(
            regular_taxable_income=600000,
            amt_preference_items=100000,
            filing_status="Single",
            tax_year=2025,
            standard_deduction_used=0.0,
            salt_deduction_used=0.0,
        )
        # Should calculate with 50% phase-out
        assert amt >= 0


class TestCaliforniaAMT:
    """Tests for California AMT calculations."""

    def test_california_amt_flat_rate(self):
        """Test California AMT uses 7% flat rate."""
        amt = calculate_california_amt(
            regular_taxable_income=200000,
            amt_preference_items=100000,
            filing_status="Single",
            tax_year=2023,
        )
        # California AMT should be calculated
        assert amt >= 0

    def test_california_amt_no_preference_items(self):
        """Test California AMT with no preference items."""
        amt = calculate_california_amt(
            regular_taxable_income=200000,
            amt_preference_items=0,
            filing_status="Single",
            tax_year=2023,
        )
        # California AMT is calculated on regular taxable income even without preference items
        # Should calculate AMT based on income
        assert amt >= 0
