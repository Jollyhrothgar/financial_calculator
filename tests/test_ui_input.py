"""Tests for input validation functions."""

from datetime import date
import pytest

from financial_calculator.ui.input import (
    validate_date,
    validate_positive_float,
    validate_positive_int,
    validate_equity_type,
    validate_filing_status,
    validate_vesting_frequency,
    validate_scenario_dates,
    create_scenario_from_dict,
)
from financial_calculator.scenarios.models import Scenario


class TestValidateDate:
    """Tests for validate_date function."""

    def test_validate_date_string(self):
        """Test validating a date string."""
        result = validate_date("2025-01-15", "test_date")
        assert result == date(2025, 1, 15)

    def test_validate_date_object_supported(self):
        """Test that validate_date accepts date objects."""
        # The function now accepts both strings and date objects
        d = date(2025, 1, 15)
        result = validate_date(d, "test_date")
        assert result == d

    def test_validate_invalid_date_string(self):
        """Test validating an invalid date string."""
        with pytest.raises(ValueError, match="Invalid.*Expected YYYY-MM-DD"):
            validate_date("invalid-date", "test_date")

    def test_validate_date_wrong_format(self):
        """Test validating date in wrong format."""
        with pytest.raises(ValueError, match="Invalid.*Expected YYYY-MM-DD"):
            validate_date("01/15/2025", "test_date")  # Wrong format


class TestValidatePositiveFloat:
    """Tests for validate_positive_float function."""

    def test_validate_positive_float_valid(self):
        """Test validating positive floats."""
        assert validate_positive_float(1.0, "value") == 1.0
        assert validate_positive_float(100.0, "value") == 100.0
        assert validate_positive_float(0.001, "value") == 0.001

    def test_validate_positive_float_zero(self):
        """Test that zero is allowed (non-negative)."""
        assert validate_positive_float(0.0, "value") == 0.0

    def test_validate_positive_float_negative(self):
        """Test that negative values raise ValueError."""
        with pytest.raises(ValueError, match="Must be non-negative"):
            validate_positive_float(-1.0, "value")


class TestValidatePositiveInt:
    """Tests for validate_positive_int function."""

    def test_validate_positive_int_valid(self):
        """Test validating positive integers."""
        assert validate_positive_int(1, "value") == 1
        assert validate_positive_int(100, "value") == 100

    def test_validate_positive_int_zero(self):
        """Test that zero is allowed (non-negative)."""
        assert validate_positive_int(0, "value") == 0

    def test_validate_positive_int_negative(self):
        """Test that negative values raise ValueError."""
        with pytest.raises(ValueError, match="Must be non-negative"):
            validate_positive_int(-1, "value")


class TestValidateEquityType:
    """Tests for validate_equity_type function."""

    def test_validate_equity_type_valid(self):
        """Test validating valid equity types."""
        assert validate_equity_type("ISO") == "ISO"
        assert validate_equity_type("NSO") == "NSO"
        assert validate_equity_type("RSU") == "RSU"

    def test_validate_equity_type_invalid(self):
        """Test validating invalid equity type."""
        with pytest.raises(ValueError, match="Invalid equity type"):
            validate_equity_type("INVALID")

    def test_validate_equity_type_case_insensitive(self):
        """Test that equity type validation is case-insensitive."""
        # The function converts to uppercase
        assert validate_equity_type("ISO") == "ISO"
        assert validate_equity_type("iso") == "ISO"  # Lowercase should work
        assert validate_equity_type("nso") == "NSO"


class TestValidateFilingStatus:
    """Tests for validate_filing_status function."""

    def test_validate_filing_status_valid(self):
        """Test validating valid filing statuses."""
        assert validate_filing_status("Single") == "Single"
        assert validate_filing_status("MarriedFilingJointly") == "MarriedFilingJointly"
        assert validate_filing_status("HeadOfHousehold") == "HeadOfHousehold"

    def test_validate_filing_status_invalid(self):
        """Test validating invalid filing status."""
        with pytest.raises(ValueError, match="Invalid filing status"):
            validate_filing_status("INVALID")

    def test_validate_filing_status_case_handling(self):
        """Test filing status case handling."""
        # Should handle various casings - "single" should normalize to "Single"
        result = validate_filing_status("single")
        assert result == "Single"  # Should normalize


class TestValidateVestingFrequency:
    """Tests for validate_vesting_frequency function."""

    def test_validate_vesting_frequency_valid(self):
        """Test validating valid vesting frequencies."""
        assert validate_vesting_frequency("monthly") == "monthly"
        assert validate_vesting_frequency("quarterly") == "quarterly"
        assert validate_vesting_frequency("annual") == "annual"
        # Should handle case
        assert validate_vesting_frequency("MONTHLY") == "monthly"

    def test_validate_vesting_frequency_invalid(self):
        """Test validating invalid vesting frequency."""
        with pytest.raises(ValueError, match="Invalid vesting frequency"):
            validate_vesting_frequency("INVALID")


class TestValidateScenarioDates:
    """Tests for validate_scenario_dates function."""

    def test_validate_scenario_dates_valid(self):
        """Test validating valid date sequence."""
        grant_date = date(2025, 1, 1)
        vesting_start = date(2025, 1, 1)
        exercise_date = date(2026, 6, 1)
        sale_date = date(2027, 6, 1)

        # Should not raise
        validate_scenario_dates(grant_date, vesting_start, exercise_date, sale_date)

    def test_validate_scenario_dates_exercise_before_vesting(self):
        """Test that exercise before vesting start raises error."""
        grant_date = date(2025, 1, 1)
        vesting_start = date(2025, 6, 1)
        exercise_date = date(2025, 3, 1)  # Before vesting start
        sale_date = date(2026, 6, 1)

        with pytest.raises(ValueError, match="Exercise date.*must be on or after vesting start"):
            validate_scenario_dates(grant_date, vesting_start, exercise_date, sale_date)

    def test_validate_scenario_dates_sale_before_exercise(self):
        """Test that sale before exercise raises error."""
        grant_date = date(2025, 1, 1)
        vesting_start = date(2025, 1, 1)
        exercise_date = date(2026, 6, 1)
        sale_date = date(2026, 3, 1)  # Before exercise

        with pytest.raises(ValueError, match="Sale date.*must be on or after exercise date"):
            validate_scenario_dates(grant_date, vesting_start, exercise_date, sale_date)


class TestCreateScenarioFromDict:
    """Tests for create_scenario_from_dict function."""

    def test_create_scenario_from_dict(self):
        """Test creating scenario from dictionary."""
        data = {
            "equity_type": "ISO",
            "grant_date": "2025-01-01",
            "shares_granted": 10000,
            "strike_price": 0.50,
            "fmv_at_grant": 0.50,
            "vesting_start_date": "2025-01-01",
            "vesting_period_years": 4,
            "cliff_years": 1,
            "vesting_frequency": "monthly",
            "exercise_date": "2026-06-01",
            "shares_to_exercise": 1250,
            "sale_date": "2027-06-01",
            "shares_to_sell": 1250,
            "fmv_at_exercise": 5.00,
            "fmv_at_sale": 10.00,
            "annual_income": 200000.0,
            "filing_status": "Single",
            "deductions": 10000.0,
        }

        scenario = create_scenario_from_dict(data)

        assert isinstance(scenario, Scenario)
        assert scenario.equity.equity_type == "ISO"
        assert scenario.equity.shares_granted == 10000
        assert scenario.vesting.period_years == 4

    def test_create_scenario_missing_required_field(self):
        """Test creating scenario with missing required field."""
        data = {
            "equity_type": "ISO",
            # Missing grant_date
            "shares_granted": 10000,
        }

        with pytest.raises((ValueError, KeyError)):
            create_scenario_from_dict(data)
