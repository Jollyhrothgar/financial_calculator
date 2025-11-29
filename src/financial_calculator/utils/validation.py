"""Input validation helpers."""

from typing import Any


def validate_positive(value: float, name: str) -> None:
    """Validate that a value is positive.

    Args:
        value: Value to validate
        name: Name of the parameter (for error messages)

    Raises:
        ValueError: If value is not positive
    """
    if value <= 0:
        raise ValueError(f"{name} must be positive, got {value}")


def validate_non_negative(value: float, name: str) -> None:
    """Validate that a value is non-negative.

    Args:
        value: Value to validate
        name: Name of the parameter (for error messages)

    Raises:
        ValueError: If value is negative
    """
    if value < 0:
        raise ValueError(f"{name} must be non-negative, got {value}")


def validate_in_range(value: float, min_val: float, max_val: float, name: str) -> None:
    """Validate that a value is within a range.

    Args:
        value: Value to validate
        min_val: Minimum allowed value
        max_val: Maximum allowed value
        name: Name of the parameter (for error messages)

    Raises:
        ValueError: If value is outside the range
    """
    if value < min_val or value > max_val:
        raise ValueError(f"{name} must be between {min_val} and {max_val}, got {value}")


def validate_one_of(value: Any, allowed: list[Any], name: str) -> None:
    """Validate that a value is one of the allowed values.

    Args:
        value: Value to validate
        allowed: List of allowed values
        name: Name of the parameter (for error messages)

    Raises:
        ValueError: If value is not in the allowed list
    """
    if value not in allowed:
        raise ValueError(f"{name} must be one of {allowed}, got {value}")
