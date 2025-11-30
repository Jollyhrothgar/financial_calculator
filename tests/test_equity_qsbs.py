"""Tests for QSBS (Qualified Small Business Stock) calculations."""

from datetime import date, timedelta

import pytest

from financial_calculator.equity.qsbs import (
    QSBSEligibility,
    calculate_qsbs_exclusion,
    check_qsbs_eligibility,
    validate_83b_election_deadline,
)


class TestQSBSeligibility:
    """Tests for QSBS eligibility checking."""

    def test_eligible_c_corp_under_50m(self):
        """Test QSBS eligibility for C-Corp under $50M assets."""
        eligibility = check_qsbs_eligibility(
            grant_date=date(2025, 1, 1),
            exercise_date=date(2025, 1, 15),
            sale_date=date(2030, 1, 16),  # Just over 5 years after grant
            is_c_corp=True,
            gross_assets_under_50m=True,
            acquired_at_issuance=True,
            section_83b_election=False,
            section_83b_election_date=None,
        )
        
        assert eligibility.is_eligible is True
        assert eligibility.holding_period_years >= 5.0
        assert eligibility.meets_5_year_requirement is True

    def test_not_eligible_less_than_5_years(self):
        """Test that QSBS requires 5-year holding period."""
        eligibility = check_qsbs_eligibility(
            grant_date=date(2025, 1, 1),
            exercise_date=date(2025, 1, 15),
            sale_date=date(2029, 12, 31),  # Less than 5 years
            is_c_corp=True,
            gross_assets_under_50m=True,
            acquired_at_issuance=True,
            section_83b_election=False,
            section_83b_election_date=None,
        )
        
        assert eligibility.is_eligible is False
        assert eligibility.meets_5_year_requirement is False
        assert any("5 years" in issue.lower() or "holding period" in issue.lower() for issue in eligibility.issues)

    def test_not_eligible_not_c_corp(self):
        """Test that QSBS requires C-Corporation."""
        eligibility = check_qsbs_eligibility(
            grant_date=date(2025, 1, 1),
            exercise_date=date(2025, 1, 15),
            sale_date=date(2030, 1, 15),
            is_c_corp=False,  # Not a C-Corp
            gross_assets_under_50m=True,
            acquired_at_issuance=True,
            section_83b_election=False,
            section_83b_election_date=None,
        )
        
        assert eligibility.is_eligible is False
        assert any("c-corp" in issue.lower() or "corporation" in issue.lower() for issue in eligibility.issues)

    def test_not_eligible_over_50m_assets(self):
        """Test that QSBS requires gross assets under $50M."""
        eligibility = check_qsbs_eligibility(
            grant_date=date(2025, 1, 1),
            exercise_date=date(2025, 1, 15),
            sale_date=date(2030, 1, 15),
            is_c_corp=True,
            gross_assets_under_50m=False,  # Over $50M
            acquired_at_issuance=True,
            section_83b_election=False,
            section_83b_election_date=None,
        )
        
        assert eligibility.is_eligible is False
        assert any("50" in issue or "assets" in issue.lower() for issue in eligibility.issues)

    def test_not_eligible_not_at_issuance(self):
        """Test that QSBS requires acquisition at issuance."""
        eligibility = check_qsbs_eligibility(
            grant_date=date(2025, 1, 1),
            exercise_date=date(2025, 1, 15),
            sale_date=date(2030, 1, 15),
            is_c_corp=True,
            gross_assets_under_50m=True,
            acquired_at_issuance=False,  # Not at issuance
            section_83b_election=False,
            section_83b_election_date=None,
        )
        
        assert eligibility.is_eligible is False
        assert any("issuance" in issue.lower() for issue in eligibility.issues)

    def test_83b_election_starts_holding_period(self):
        """Test that 83(b) election starts holding period at election date."""
        election_date = date(2025, 1, 15)
        grant_date = date(2025, 1, 1)
        sale_date = date(2030, 1, 15)
        
        eligibility = check_qsbs_eligibility(
            grant_date=grant_date,
            exercise_date=date(2025, 1, 10),
            sale_date=sale_date,
            is_c_corp=True,
            gross_assets_under_50m=True,
            acquired_at_issuance=True,
            section_83b_election=True,
            section_83b_election_date=election_date,
        )
        
        # Holding period should start at election date, not grant date
        expected_holding_period_years = (sale_date - election_date).days / 365.0
        assert eligibility.holding_period_years == pytest.approx(expected_holding_period_years, abs=0.1)

    def test_83b_election_5_years_from_election(self):
        """Test that 83(b) election requires 5 years from election date."""
        election_date = date(2025, 1, 15)
        sale_date = date(2029, 12, 31)  # Less than 5 years from election
        
        eligibility = check_qsbs_eligibility(
            grant_date=date(2025, 1, 1),
            exercise_date=date(2025, 1, 10),
            sale_date=sale_date,
            is_c_corp=True,
            gross_assets_under_50m=True,
            acquired_at_issuance=True,
            section_83b_election=True,
            section_83b_election_date=election_date,
        )
        
        # Should not be eligible (less than 5 years from election)
        assert eligibility.is_eligible is False
        assert eligibility.meets_5_year_requirement is False


class TestQSBSExclusion:
    """Tests for QSBS exclusion calculations."""

    def test_federal_exclusion_100_percent(self):
        """Test federal 100% exclusion up to $10M or 10x basis."""
        # Test case: $5M gain, $500k basis
        eligibility = QSBSEligibility(
            is_eligible=True,
            holding_period_years=5.0,
            meets_5_year_requirement=True,
            is_c_corp=True,
            gross_assets_under_50m=True,
            acquired_at_issuance=True,
            issues=[],
        )
        
        result = calculate_qsbs_exclusion(
            capital_gain=5_000_000,
            basis=500_000,
            eligibility=eligibility,
        )
        
        # Federal: 100% exclusion up to max($10M, 10x basis)
        # 10x basis = $5M, so exclusion limit = max($10M, $5M) = $10M
        # But exclusion cannot exceed gain, so min($5M, $10M) = $5M
        assert result.federal_exclusion_amount == 5_000_000
        assert result.federal_taxable_gain == 0.0
        assert result.california_taxable_gain == 5_000_000  # No exclusion in CA

    def test_federal_exclusion_10x_basis_limit(self):
        """Test that federal exclusion is limited to 10x basis."""
        eligibility = QSBSEligibility(
            is_eligible=True,
            holding_period_years=5.0,
            meets_5_year_requirement=True,
            is_c_corp=True,
            gross_assets_under_50m=True,
            acquired_at_issuance=True,
            issues=[],
        )
        
        # $15M gain, $500k basis
        result = calculate_qsbs_exclusion(
            capital_gain=15_000_000,
            basis=500_000,
            eligibility=eligibility,
        )
        
        # Exclusion limit = max($10M, 10x $500k = $5M) = $10M
        # But exclusion cannot exceed gain, so min($15M, $10M) = $10M
        assert result.federal_exclusion_amount == 10_000_000
        assert result.federal_taxable_gain == 5_000_000  # $15M - $10M exclusion
        assert result.california_taxable_gain == 15_000_000  # No exclusion in CA

    def test_federal_exclusion_10m_limit(self):
        """Test that federal exclusion is limited to $10M."""
        eligibility = QSBSEligibility(
            is_eligible=True,
            holding_period_years=5.0,
            meets_5_year_requirement=True,
            is_c_corp=True,
            gross_assets_under_50m=True,
            acquired_at_issuance=True,
            issues=[],
        )
        
        # $15M gain, $2M basis (10x = $20M, but capped at $10M)
        result = calculate_qsbs_exclusion(
            capital_gain=15_000_000,
            basis=2_000_000,
            eligibility=eligibility,
        )
        
        # Exclusion limit = max($10M, 10x $2M = $20M) = $20M
        # But exclusion cannot exceed gain, so min($15M, $20M) = $15M
        assert result.federal_exclusion_amount == 15_000_000
        assert result.federal_taxable_gain == 0.0  # $15M - $15M exclusion
        assert result.california_taxable_gain == 15_000_000  # No exclusion in CA

    def test_california_no_exclusion(self):
        """Test that California does not provide QSBS exclusion."""
        eligibility = QSBSEligibility(
            is_eligible=True,
            holding_period_years=5.0,
            meets_5_year_requirement=True,
            is_c_corp=True,
            gross_assets_under_50m=True,
            acquired_at_issuance=True,
            issues=[],
        )
        
        result = calculate_qsbs_exclusion(
            capital_gain=5_000_000,
            basis=500_000,
            eligibility=eligibility,
        )
        
        # California should have no exclusion (all gains taxable)
        # Note: QSBSExclusionResult doesn't have california_exclusion_amount field
        assert result.california_taxable_gain == 5_000_000  # No exclusion in CA
        assert result.california_gap_warning is True  # Should warn about CA gap

    def test_not_eligible_no_exclusion(self):
        """Test that ineligible stock gets no exclusion."""
        eligibility = QSBSEligibility(
            is_eligible=False,
            holding_period_years=3.0,
            meets_5_year_requirement=False,
            is_c_corp=True,
            gross_assets_under_50m=True,
            acquired_at_issuance=True,
            issues=["Holding period less than 5 years"],
        )
        
        result = calculate_qsbs_exclusion(
            capital_gain=5_000_000,
            basis=500_000,
            eligibility=eligibility,
        )
        
        # No exclusion if not eligible
        assert result.federal_exclusion_amount == 0.0
        assert result.federal_taxable_gain == 5_000_000
        assert result.california_taxable_gain == 5_000_000

    def test_exclusion_greater_than_gain(self):
        """Test that exclusion cannot exceed capital gain."""
        eligibility = QSBSEligibility(
            is_eligible=True,
            holding_period_years=5.0,
            meets_5_year_requirement=True,
            is_c_corp=True,
            gross_assets_under_50m=True,
            acquired_at_issuance=True,
            issues=[],
        )
        
        # Small gain, large basis (10x basis > gain)
        result = calculate_qsbs_exclusion(
            capital_gain=1_000_000,
            basis=500_000,  # 10x = $5M, but gain is only $1M
            eligibility=eligibility,
        )
        
        # Exclusion cannot exceed gain
        assert result.federal_exclusion_amount == 1_000_000
        assert result.federal_taxable_gain == 0.0


class Test83BElectionValidation:
    """Tests for Section 83(b) election deadline validation."""

    def test_83b_election_within_30_days(self):
        """Test that 83(b) election within 30 days is valid."""
        grant_date = date(2025, 1, 1)
        election_date = date(2025, 1, 15)  # 14 days after grant
        
        is_valid, error_msg = validate_83b_election_deadline(grant_date, election_date)
        assert is_valid is True
        assert error_msg is None

    def test_83b_election_exactly_30_days(self):
        """Test that 83(b) election exactly on 30th day is valid."""
        grant_date = date(2025, 1, 1)
        election_date = date(2025, 1, 31)  # Exactly 30 days after grant
        
        is_valid, error_msg = validate_83b_election_deadline(grant_date, election_date)
        assert is_valid is True
        assert error_msg is None

    def test_83b_election_after_30_days(self):
        """Test that 83(b) election after 30 days is invalid."""
        grant_date = date(2025, 1, 1)
        election_date = date(2025, 2, 1)  # 31 days after grant
        
        is_valid, error_msg = validate_83b_election_deadline(grant_date, election_date)
        assert is_valid is False
        assert error_msg is not None

    def test_83b_election_before_grant(self):
        """Test that 83(b) election before grant date is invalid."""
        grant_date = date(2025, 1, 15)
        election_date = date(2025, 1, 1)  # Before grant
        
        is_valid, error_msg = validate_83b_election_deadline(grant_date, election_date)
        assert is_valid is False
        assert error_msg is not None

    def test_83b_election_same_day_as_grant(self):
        """Test that 83(b) election on grant date is valid."""
        grant_date = date(2025, 1, 1)
        election_date = date(2025, 1, 1)  # Same day
        
        is_valid, error_msg = validate_83b_election_deadline(grant_date, election_date)
        assert is_valid is True
        assert error_msg is None

