"""Input collection and validation for financial calculator."""

from datetime import date
from typing import Any

from financial_calculator.scenarios.models import (
    EquityGrant,
    ExerciseScenario,
    PersonalInfo,
    Scenario,
    VestingSchedule,
)


def validate_date(date_str: str | date, field_name: str = "date") -> date:
    """Validate and parse a date string or date object.

    Args:
        date_str: Date string in YYYY-MM-DD format or date object
        field_name: Name of the field for error messages

    Returns:
        Parsed date object

    Raises:
        ValueError: If date string is invalid
    """
    # If already a date object, return it
    if isinstance(date_str, date):
        return date_str

    # Otherwise, parse the string
    try:
        return date.fromisoformat(date_str)
    except ValueError as e:
        raise ValueError(f"Invalid {field_name}: {date_str}. Expected YYYY-MM-DD format.") from e


def validate_positive_float(value: Any, field_name: str = "value") -> float:
    """Validate that a value is a positive float.

    Args:
        value: Value to validate
        field_name: Name of the field for error messages

    Returns:
        Validated float value

    Raises:
        ValueError: If value is not a positive float
    """
    try:
        float_value = float(value)
    except (ValueError, TypeError) as e:
        raise ValueError(f"Invalid {field_name}: {value}. Must be a number.") from e

    if float_value < 0:
        raise ValueError(f"Invalid {field_name}: {float_value}. Must be non-negative.")

    return float_value


def validate_positive_int(value: Any, field_name: str = "value") -> int:
    """Validate that a value is a positive integer.

    Args:
        value: Value to validate
        field_name: Name of the field for error messages

    Returns:
        Validated integer value

    Raises:
        ValueError: If value is not a positive integer
    """
    try:
        int_value = int(value)
    except (ValueError, TypeError) as e:
        raise ValueError(f"Invalid {field_name}: {value}. Must be an integer.") from e

    if int_value < 0:
        raise ValueError(f"Invalid {field_name}: {int_value}. Must be non-negative.")

    return int_value


def validate_equity_type(equity_type: str) -> str:
    """Validate equity type.

    Args:
        equity_type: Equity type string

    Returns:
        Validated equity type (uppercase)

    Raises:
        ValueError: If equity type is not supported
    """
    valid_types = {"ISO", "NSO", "RSU"}
    equity_type_upper = equity_type.upper()

    if equity_type_upper not in valid_types:
        raise ValueError(f"Invalid equity type: {equity_type}. Must be one of {valid_types}.")

    return equity_type_upper


def validate_filing_status(filing_status: str) -> str:
    """Validate filing status.

    Args:
        filing_status: Filing status string

    Returns:
        Validated filing status (capitalized)

    Raises:
        ValueError: If filing status is not supported
    """
    valid_statuses = {"Single", "MarriedFilingJointly", "HeadOfHousehold"}
    # Convert to proper case
    status = filing_status.replace("_", "").replace(" ", "")
    status = status[0].upper() + status[1:] if status else status

    if status not in valid_statuses:
        raise ValueError(
            f"Invalid filing status: {filing_status}. Must be one of {valid_statuses}."
        )

    return status


def validate_vesting_frequency(frequency: str) -> str:
    """Validate vesting frequency.

    Args:
        frequency: Vesting frequency string

    Returns:
        Validated frequency (lowercase)

    Raises:
        ValueError: If frequency is not supported
    """
    valid_frequencies = {"monthly", "quarterly", "annual"}
    frequency_lower = frequency.lower()

    if frequency_lower not in valid_frequencies:
        raise ValueError(
            f"Invalid vesting frequency: {frequency}. Must be one of {valid_frequencies}."
        )

    return frequency_lower


def validate_scenario_dates(
    grant_date: date,
    vesting_start: date,
    exercise_date: date,
    sale_date: date,
) -> None:
    """Validate that dates are in logical order.

    Args:
        grant_date: Grant date
        vesting_start: Vesting start date
        exercise_date: Exercise date
        sale_date: Sale date

    Raises:
        ValueError: If dates are not in logical order
    """
    if vesting_start < grant_date:
        raise ValueError(
            f"Vesting start date ({vesting_start}) must be on or after grant date ({grant_date})"
        )

    if exercise_date < vesting_start:
        raise ValueError(
            f"Exercise date ({exercise_date}) must be on or after vesting start ({vesting_start})"
        )

    if sale_date < exercise_date:
        raise ValueError(
            f"Sale date ({sale_date}) must be on or after exercise date ({exercise_date})"
        )


def create_scenario_from_dict(data: dict[str, Any]) -> Scenario:
    """Create a Scenario from a dictionary of input data.

    Supports both flat and nested dictionary structures.
    If nested (with 'equity', 'vesting', 'scenario', 'personal' keys),
    extracts from nested structure. Otherwise assumes flat structure.

    Args:
        data: Dictionary containing scenario parameters (flat or nested)

    Returns:
        Validated Scenario object

    Raises:
        ValueError: If any validation fails
    """
    # Check if nested structure (has 'equity' key)
    if "equity" in data and isinstance(data["equity"], dict):
        # Nested structure - extract from sections
        equity_data = data.get("equity", {})
        vesting_data = data.get("vesting", {})
        scenario_data = data.get("scenario", {})
        personal_data = data.get("personal", {})

        # Flatten for processing
        data = {
            "equity_type": equity_data.get("type", "ISO"),
            "grant_date": equity_data["grant_date"],
            "shares_granted": equity_data["shares_granted"],
            "strike_price": equity_data.get("strike_price", 0.0),
            "fmv_at_grant": equity_data["fmv_at_grant"],
            "vesting_start": vesting_data.get("start_date", equity_data["grant_date"]),
            "vesting_years": int(vesting_data.get("period_years", 4.0)),
            "cliff_years": int(vesting_data.get("cliff_years", 1.0)),
            "vesting_frequency": vesting_data.get("frequency", "monthly"),
            "exercise_date": scenario_data["exercise_date"],
            "shares_to_exercise": scenario_data.get(
                "shares_to_exercise", equity_data["shares_granted"]
            ),
            "sale_date": scenario_data["sale_date"],
            "shares_to_sell": scenario_data.get(
                "shares_to_sell",
                scenario_data.get("shares_to_exercise", equity_data["shares_granted"]),
            ),
            "fmv_at_exercise": scenario_data.get("fmv_at_exercise", equity_data["fmv_at_grant"]),
            "fmv_at_sale": scenario_data.get(
                "fmv_at_sale", scenario_data.get("fmv_at_exercise", equity_data["fmv_at_grant"])
            ),
            "annual_income": personal_data.get("annual_income", 0.0),
            "filing_status": personal_data.get("filing_status", "Single"),
            "deductions": personal_data.get("deductions", 0.0),
            "salt_deduction": personal_data.get("salt_deduction", 0.0),
            "state": personal_data.get("state", "CA"),
        }

    # Extract and validate equity information
    equity_type = validate_equity_type(data.get("equity_type", "ISO"))
    grant_date = validate_date(data["grant_date"], "grant_date")
    shares_granted = validate_positive_int(data["shares_granted"], "shares_granted")
    strike_price = validate_positive_float(data.get("strike_price", 0.0), "strike_price")
    fmv_at_grant = validate_positive_float(data["fmv_at_grant"], "fmv_at_grant")

    equity = EquityGrant(
        equity_type=equity_type,
        grant_date=grant_date,
        shares_granted=shares_granted,
        strike_price=strike_price,
        fmv_at_grant=fmv_at_grant,
    )

    # Extract and validate vesting information
    vesting_start = validate_date(data.get("vesting_start", data["grant_date"]), "vesting_start")
    vesting_years = int(validate_positive_float(data.get("vesting_years", 4.0), "vesting_years"))
    cliff_years = int(validate_positive_float(data.get("cliff_years", 1.0), "cliff_years"))
    vesting_frequency = validate_vesting_frequency(data.get("vesting_frequency", "monthly"))

    vesting = VestingSchedule(
        start_date=vesting_start,
        period_years=vesting_years,
        cliff_years=cliff_years,
        frequency=vesting_frequency,
    )

    # Extract and validate exercise information
    exercise_date = validate_date(data["exercise_date"], "exercise_date")
    shares_to_exercise = validate_positive_int(
        data.get("shares_to_exercise", shares_granted), "shares_to_exercise"
    )
    sale_date = validate_date(data["sale_date"], "sale_date")
    shares_to_sell = validate_positive_int(
        data.get("shares_to_sell", shares_to_exercise), "shares_to_sell"
    )
    fmv_at_exercise = validate_positive_float(
        data.get("fmv_at_exercise", fmv_at_grant), "fmv_at_exercise"
    )
    fmv_at_sale = validate_positive_float(data.get("fmv_at_sale", fmv_at_exercise), "fmv_at_sale")

    exercise = ExerciseScenario(
        exercise_date=exercise_date,
        shares_to_exercise=shares_to_exercise,
        sale_date=sale_date,
        shares_to_sell=shares_to_sell,
        fmv_at_exercise=fmv_at_exercise,
        fmv_at_sale=fmv_at_sale,
    )

    # Extract and validate personal information
    annual_income = validate_positive_float(data.get("annual_income", 0.0), "annual_income")
    filing_status = validate_filing_status(data.get("filing_status", "Single"))
    deductions = validate_positive_float(data.get("deductions", 0.0), "deductions")
    salt_deduction = validate_positive_float(data.get("salt_deduction", 0.0), "salt_deduction")
    state = data.get("state", "CA")

    personal = PersonalInfo(
        annual_income=annual_income,
        filing_status=filing_status,
        deductions=deductions,
        salt_deduction=salt_deduction,
        state=state,
    )

    # Validate date ordering
    validate_scenario_dates(grant_date, vesting_start, exercise_date, sale_date)

    # Validate share counts
    if shares_to_exercise > shares_granted:
        raise ValueError(
            f"Shares to exercise ({shares_to_exercise}) cannot exceed shares granted ({shares_granted})"
        )

    if shares_to_sell > shares_to_exercise:
        raise ValueError(
            f"Shares to sell ({shares_to_sell}) cannot exceed shares to exercise ({shares_to_exercise})"
        )

    return Scenario(equity=equity, vesting=vesting, exercise=exercise, personal=personal)
