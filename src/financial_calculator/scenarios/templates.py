"""Scenario templates for common strategies."""

from datetime import date, timedelta

from financial_calculator.scenarios.models import (
    EquityGrant,
    ExerciseScenario,
    PersonalInfo,
    Scenario,
    VestingSchedule,
)


def create_early_bird_template(
    grant_date: date,
    shares_granted: int,
    strike_price: float,
    fmv_at_grant: float,
    vesting_years: int,
    cliff_years: int,
    annual_income: float,
    filing_status: str,
    deductions: float,
    sale_date: date,
    fmv_at_sale: float,
) -> Scenario:
    """Create "Early Bird" scenario template.

    Early Bird strategy: Early exercise immediately with 83(b) election.
    This maximizes QSBS eligibility by starting the 5-year clock at grant.

    Args:
        grant_date: Date equity was granted
        shares_granted: Total shares granted
        strike_price: Exercise price per share
        fmv_at_grant: Fair market value at grant
        vesting_years: Total vesting period in years
        cliff_years: Cliff period in years
        annual_income: Annual ordinary income
        filing_status: Tax filing status
        deductions: Estimated deductions
        sale_date: Proposed sale date
        fmv_at_sale: Fair market value at sale

    Returns:
        Scenario configured for early exercise strategy
    """
    # Early exercise: exercise immediately at grant
    exercise_date = grant_date

    return Scenario(
        equity=EquityGrant(
            equity_type="ISO",
            grant_date=grant_date,
            shares_granted=shares_granted,
            strike_price=strike_price,
            fmv_at_grant=fmv_at_grant,
        ),
        vesting=VestingSchedule(
            start_date=grant_date,
            period_years=vesting_years,
            cliff_years=cliff_years,
            frequency="monthly",
        ),
        exercise=ExerciseScenario(
            exercise_date=exercise_date,
            shares_to_exercise=shares_granted,  # Exercise all shares immediately
            sale_date=sale_date,
            shares_to_sell=shares_granted,  # Sell all shares
            fmv_at_exercise=fmv_at_grant,  # No spread at exercise
            fmv_at_sale=fmv_at_sale,
        ),
        personal=PersonalInfo(
            annual_income=annual_income,
            filing_status=filing_status,
            deductions=deductions,
        ),
    )


def create_conservative_vest_template(
    grant_date: date,
    shares_granted: int,
    strike_price: float,
    fmv_at_grant: float,
    vesting_years: int,
    cliff_years: int,
    annual_income: float,
    filing_status: str,
    deductions: float,
    exercise_date: date,
    sale_date: date,
    fmv_at_exercise: float,
    fmv_at_sale: float,
    shares_to_exercise: int,
    shares_to_sell: int,
) -> Scenario:
    """Create "Conservative Vest" scenario template.

    Conservative Vest strategy: Wait for full vesting before exercising.
    This minimizes upfront cost but delays QSBS eligibility.

    Args:
        grant_date: Date equity was granted
        shares_granted: Total shares granted
        strike_price: Exercise price per share
        fmv_at_grant: Fair market value at grant
        vesting_years: Total vesting period in years
        cliff_years: Cliff period in years
        annual_income: Annual ordinary income
        filing_status: Tax filing status
        deductions: Estimated deductions
        exercise_date: Date to exercise (after vesting)
        sale_date: Date to sell
        fmv_at_exercise: Fair market value at exercise
        fmv_at_sale: Fair market value at sale
        shares_to_exercise: Number of shares to exercise
        shares_to_sell: Number of shares to sell

    Returns:
        Scenario configured for conservative vesting strategy
    """
    return Scenario(
        equity=EquityGrant(
            equity_type="ISO",
            grant_date=grant_date,
            shares_granted=shares_granted,
            strike_price=strike_price,
            fmv_at_grant=fmv_at_grant,
        ),
        vesting=VestingSchedule(
            start_date=grant_date,
            period_years=vesting_years,
            cliff_years=cliff_years,
            frequency="monthly",
        ),
        exercise=ExerciseScenario(
            exercise_date=exercise_date,
            shares_to_exercise=shares_to_exercise,
            sale_date=sale_date,
            shares_to_sell=shares_to_sell,
            fmv_at_exercise=fmv_at_exercise,
            fmv_at_sale=fmv_at_sale,
        ),
        personal=PersonalInfo(
            annual_income=annual_income,
            filing_status=filing_status,
            deductions=deductions,
        ),
    )


def create_cashless_trap_template(
    grant_date: date,
    shares_granted: int,
    strike_price: float,
    fmv_at_grant: float,
    vesting_years: int,
    cliff_years: int,
    annual_income: float,
    filing_status: str,
    deductions: float,
    exercise_date: date,
    sale_date: date,
    fmv_at_exercise: float,
    fmv_at_sale: float,
    shares_to_exercise: int,
    shares_to_sell: int,
) -> Scenario:
    """Create "Cashless Trap" scenario template.

    Cashless Trap: Exercise and sell immediately (cashless exercise).
    This avoids upfront cost but triggers ordinary income tax on the spread.

    Args:
        grant_date: Date equity was granted
        shares_granted: Total shares granted
        strike_price: Exercise price per share
        fmv_at_grant: Fair market value at grant
        vesting_years: Total vesting period in years
        cliff_years: Cliff period in years
        annual_income: Annual ordinary income
        filing_status: Tax filing status
        deductions: Estimated deductions
        exercise_date: Date to exercise
        sale_date: Date to sell (same as exercise for cashless)
        fmv_at_exercise: Fair market value at exercise
        fmv_at_sale: Fair market value at sale
        shares_to_exercise: Number of shares to exercise
        shares_to_sell: Number of shares to sell

    Returns:
        Scenario configured for cashless exercise strategy
    """
    # For cashless trap, exercise and sell on the same date
    return Scenario(
        equity=EquityGrant(
            equity_type="NSO",  # Cashless exercise typically uses NSOs
            grant_date=grant_date,
            shares_granted=shares_granted,
            strike_price=strike_price,
            fmv_at_grant=fmv_at_grant,
        ),
        vesting=VestingSchedule(
            start_date=grant_date,
            period_years=vesting_years,
            cliff_years=cliff_years,
            frequency="monthly",
        ),
        exercise=ExerciseScenario(
            exercise_date=exercise_date,
            shares_to_exercise=shares_to_exercise,
            sale_date=sale_date,  # Same as exercise for cashless
            shares_to_sell=shares_to_sell,
            fmv_at_exercise=fmv_at_exercise,
            fmv_at_sale=fmv_at_sale,
        ),
        personal=PersonalInfo(
            annual_income=annual_income,
            filing_status=filing_status,
            deductions=deductions,
        ),
    )
