"""Tests for validation utility functions."""

import pytest

from financial_calculator.utils.validation import (
    validate_in_range,
    validate_non_negative,
    validate_one_of,
    validate_positive,
)


class TestValidatePositive:
    """Tests for validate_positive function."""

    def test_validate_positive_valid(self):
        """Test validating positive values."""
        validate_positive(1.0, "value")
        validate_positive(100.0, "value")
        validate_positive(0.001, "value")

    def test_validate_positive_zero(self):
        """Test that zero raises ValueError."""
        with pytest.raises(ValueError, match="must be positive"):
            validate_positive(0.0, "value")

    def test_validate_positive_negative(self):
        """Test that negative values raise ValueError."""
        with pytest.raises(ValueError, match="must be positive"):
            validate_positive(-1.0, "value")
        with pytest.raises(ValueError, match="must be positive"):
            validate_positive(-100.0, "value")


class TestValidateNonNegative:
    """Tests for validate_non_negative function."""

    def test_validate_non_negative_valid(self):
        """Test validating non-negative values."""
        validate_non_negative(0.0, "value")
        validate_non_negative(1.0, "value")
        validate_non_negative(100.0, "value")

    def test_validate_non_negative_negative(self):
        """Test that negative values raise ValueError."""
        with pytest.raises(ValueError, match="must be non-negative"):
            validate_non_negative(-1.0, "value")
        with pytest.raises(ValueError, match="must be non-negative"):
            validate_non_negative(-0.001, "value")


class TestValidateInRange:
    """Tests for validate_in_range function."""

    def test_validate_in_range_valid(self):
        """Test validating values within range."""
        validate_in_range(5.0, 0.0, 10.0, "value")
        validate_in_range(0.0, 0.0, 10.0, "value")  # At minimum
        validate_in_range(10.0, 0.0, 10.0, "value")  # At maximum

    def test_validate_in_range_below_minimum(self):
        """Test that values below minimum raise ValueError."""
        with pytest.raises(ValueError, match="must be between"):
            validate_in_range(-1.0, 0.0, 10.0, "value")

    def test_validate_in_range_above_maximum(self):
        """Test that values above maximum raise ValueError."""
        with pytest.raises(ValueError, match="must be between"):
            validate_in_range(11.0, 0.0, 10.0, "value")

    def test_validate_in_range_negative_range(self):
        """Test validating with negative range."""
        validate_in_range(-5.0, -10.0, 0.0, "value")
        with pytest.raises(ValueError, match="must be between"):
            validate_in_range(-11.0, -10.0, 0.0, "value")


class TestValidateOneOf:
    """Tests for validate_one_of function."""

    def test_validate_one_of_valid(self):
        """Test validating values in allowed list."""
        validate_one_of("ISO", ["ISO", "NSO", "RSU"], "equity_type")
        validate_one_of("NSO", ["ISO", "NSO", "RSU"], "equity_type")
        validate_one_of(1, [1, 2, 3], "number")

    def test_validate_one_of_invalid(self):
        """Test that values not in allowed list raise ValueError."""
        with pytest.raises(ValueError, match="must be one of"):
            validate_one_of("INVALID", ["ISO", "NSO", "RSU"], "equity_type")

    def test_validate_one_of_empty_list(self):
        """Test validating against empty list."""
        with pytest.raises(ValueError, match="must be one of"):
            validate_one_of("anything", [], "value")

    def test_validate_one_of_numeric_types(self):
        """Test validating numeric types."""
        validate_one_of(1, [1, 2, 3], "number")
        validate_one_of(1.0, [1.0, 2.0, 3.0], "number")
        with pytest.raises(ValueError):
            validate_one_of(4, [1, 2, 3], "number")
