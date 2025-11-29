"""Vesting schedule calculations."""

from datetime import date
from typing import Literal

from financial_calculator.utils.validation import validate_non_negative, validate_one_of


def calculate_vested_shares(
    grant_date: date,
    vesting_start_date: date,
    total_vesting_period_years: int,
    cliff_period_years: int,
    vesting_frequency: Literal["monthly", "quarterly", "annual"],
    number_of_shares_granted: int,
    target_date: date,
) -> int:
    """Calculate the number of vested shares by a given target date.

    Args:
        grant_date: The date the equity was granted
        vesting_start_date: The date vesting begins
        total_vesting_period_years: Total years for the vesting schedule
        cliff_period_years: Years before any shares vest
        vesting_frequency: 'monthly', 'quarterly', or 'annual'
        number_of_shares_granted: Total shares granted
        target_date: The date for which vested shares are to be calculated

    Returns:
        The number of vested shares

    Raises:
        ValueError: If vesting frequency is invalid or parameters are invalid
    """
    validate_non_negative(total_vesting_period_years, "total_vesting_period_years")
    validate_non_negative(cliff_period_years, "cliff_period_years")
    validate_non_negative(number_of_shares_granted, "number_of_shares_granted")
    validate_one_of(vesting_frequency, ["monthly", "quarterly", "annual"], "vesting_frequency")

    # If target_date is before vesting starts, no shares have vested
    if target_date < vesting_start_date:
        return 0

    # Calculate the date the cliff ends and first vesting can occur
    # The first vesting event (if any) occurs ON or AFTER this date.
    cliff_end_date = vesting_start_date.replace(year=vesting_start_date.year + cliff_period_years)

    # Handle leap years for February 29
    if (
        vesting_start_date.month == 2
        and vesting_start_date.day == 29
        and not _is_leap_year(cliff_end_date.year)
    ):
        cliff_end_date = cliff_end_date.replace(day=28)

    # If target_date is before the cliff end date, no shares have vested
    if target_date < cliff_end_date:
        return 0

    # Calculate total vesting events over the full period
    if vesting_frequency == "monthly":
        total_vesting_events_overall = total_vesting_period_years * 12
        interval_months = 1
    elif vesting_frequency == "quarterly":
        total_vesting_events_overall = total_vesting_period_years * 4
        interval_months = 3
    elif vesting_frequency == "annual":
        total_vesting_events_overall = total_vesting_period_years * 1
        interval_months = 12
    else:
        raise ValueError("Invalid vesting frequency. Must be 'monthly', 'quarterly', or 'annual'.")

    # If total_vesting_period_years is 0, all shares vest immediately if cliff is passed
    if total_vesting_period_years == 0:
        return number_of_shares_granted

    # Determine shares per vesting event
    # Avoid division by zero if total_vesting_events_overall happens to be 0
    if total_vesting_events_overall == 0:
        return 0

    shares_per_event = number_of_shares_granted / total_vesting_events_overall

    # Calculate how many full vesting intervals have passed from cliff_end_date up to target_date.
    # This includes the vesting event at cliff_end_date itself.

    # Calculate months from cliff_end_date to target_date
    months_from_cliff_to_target = (target_date.year - cliff_end_date.year) * 12 + (
        target_date.month - cliff_end_date.month
    )

    # If target_date's day is before cliff_end_date's day, then the current
    # month/interval is not fully completed yet
    if target_date.day < cliff_end_date.day:
        months_from_cliff_to_target -= 1

    completed_events = 0
    if interval_months > 0:  # Ensure we don't divide by zero
        completed_events = max(0, (months_from_cliff_to_target // interval_months) + 1)
    else:
        completed_events = 0  # Should not happen with valid vesting frequencies

    # Cap completed events at total_vesting_events_overall
    # (e.g., if target_date is far in the future)
    completed_events = min(completed_events, total_vesting_events_overall)

    vested_shares = int(completed_events * shares_per_event)

    # Ensure vested shares do not exceed the total granted shares
    vested_shares = min(vested_shares, number_of_shares_granted)

    return vested_shares


def _is_leap_year(year: int) -> bool:
    """Check if a year is a leap year.

    Args:
        year: Year to check

    Returns:
        True if leap year, False otherwise
    """
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
