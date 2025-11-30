"""Date utility functions."""

from datetime import date, datetime
from typing import Union


def parse_date(date_str: Union[str, date, datetime]) -> date:
    """Parse a date string or date object into a date.

    Args:
        date_str: Date as string (YYYY-MM-DD), date, or datetime object

    Returns:
        date object

    Raises:
        ValueError: If date string cannot be parsed
    """
    # Check datetime first since datetime is a subclass of date
    if isinstance(date_str, datetime):
        return date_str.date()
    if isinstance(date_str, date):
        return date_str
    if isinstance(date_str, str):
        return datetime.strptime(date_str, "%Y-%m-%d").date()
    raise ValueError(f"Cannot parse date: {date_str}")


def format_date(d: date) -> str:
    """Format a date as YYYY-MM-DD string.

    Args:
        d: date object

    Returns:
        Formatted date string
    """
    return d.isoformat()


def get_tax_year(d: date) -> int:
    """Get the tax year for a given date.

    Args:
        d: date object

    Returns:
        Tax year (calendar year)
    """
    return d.year


def years_between(start: date, end: date) -> float:
    """Calculate the number of years between two dates.

    Args:
        start: Start date
        end: End date

    Returns:
        Number of years as a float
    """
    delta = end - start
    return delta.days / 365.25
