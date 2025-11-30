"""Tests for date utility functions."""

from datetime import date, datetime

import pytest

from financial_calculator.utils.dates import (
    format_date,
    get_tax_year,
    parse_date,
    years_between,
)


class TestParseDate:
    """Tests for parse_date function."""

    def test_parse_date_string(self):
        """Test parsing a date string."""
        result = parse_date("2025-01-15")
        assert result == date(2025, 1, 15)

    def test_parse_date_object(self):
        """Test parsing a date object (should return as-is)."""
        d = date(2025, 1, 15)
        result = parse_date(d)
        assert result == d
        assert result is d  # Should return same object

    def test_parse_datetime_object(self):
        """Test parsing a datetime object."""
        dt = datetime(2025, 1, 15, 10, 30, 0)
        result = parse_date(dt)
        assert isinstance(result, date)
        assert result == date(2025, 1, 15)

    def test_parse_invalid_string(self):
        """Test parsing an invalid date string."""
        with pytest.raises(ValueError):
            parse_date("invalid-date")

    def test_parse_invalid_type(self):
        """Test parsing an invalid type."""
        with pytest.raises(ValueError):
            parse_date(12345)  # type: ignore


class TestFormatDate:
    """Tests for format_date function."""

    def test_format_date(self):
        """Test formatting a date."""
        d = date(2025, 1, 15)
        result = format_date(d)
        assert result == "2025-01-15"

    def test_format_date_edge_cases(self):
        """Test formatting edge case dates."""
        # First day of year
        assert format_date(date(2025, 1, 1)) == "2025-01-01"
        # Last day of year
        assert format_date(date(2025, 12, 31)) == "2025-12-31"
        # Leap year
        assert format_date(date(2024, 2, 29)) == "2024-02-29"


class TestGetTaxYear:
    """Tests for get_tax_year function."""

    def test_get_tax_year(self):
        """Test getting tax year from date."""
        assert get_tax_year(date(2025, 1, 15)) == 2025
        assert get_tax_year(date(2025, 12, 31)) == 2025
        assert get_tax_year(date(2026, 1, 1)) == 2026

    def test_get_tax_year_edge_cases(self):
        """Test tax year edge cases."""
        # January 1
        assert get_tax_year(date(2025, 1, 1)) == 2025
        # December 31
        assert get_tax_year(date(2025, 12, 31)) == 2025
        # Year boundary
        assert get_tax_year(date(2024, 12, 31)) == 2024
        assert get_tax_year(date(2025, 1, 1)) == 2025


class TestYearsBetween:
    """Tests for years_between function."""

    def test_years_between_exact_year(self):
        """Test calculating years between dates exactly one year apart."""
        start = date(2025, 1, 1)
        end = date(2026, 1, 1)
        result = years_between(start, end)
        assert abs(result - 1.0) < 0.01

    def test_years_between_half_year(self):
        """Test calculating years between dates half a year apart."""
        start = date(2025, 1, 1)
        end = date(2025, 7, 1)
        result = years_between(start, end)
        assert abs(result - 0.5) < 0.01

    def test_years_between_same_date(self):
        """Test calculating years between same date."""
        d = date(2025, 6, 15)
        result = years_between(d, d)
        assert abs(result - 0.0) < 0.001

    def test_years_between_reverse_order(self):
        """Test calculating years between dates in reverse order (negative)."""
        start = date(2026, 1, 1)
        end = date(2025, 1, 1)
        result = years_between(start, end)
        assert result < 0
        assert abs(result + 1.0) < 0.01

    def test_years_between_leap_year(self):
        """Test calculating years across a leap year."""
        start = date(2024, 1, 1)
        end = date(2025, 1, 1)
        result = years_between(start, end)
        # 2024 is a leap year (366 days)
        expected = 366 / 365.25
        assert abs(result - expected) < 0.01

    def test_years_between_multiple_years(self):
        """Test calculating years between dates multiple years apart."""
        start = date(2020, 1, 1)
        end = date(2025, 1, 1)
        result = years_between(start, end)
        assert abs(result - 5.0) < 0.1
