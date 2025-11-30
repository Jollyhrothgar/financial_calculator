"""Multi-year horizon modeling for equity compensation planning."""

from dataclasses import dataclass, field
from datetime import date
from typing import Literal

from financial_calculator.equity.base import EquityCalculationResult
from financial_calculator.scenarios.models import EquityGrant, PersonalInfo, VestingSchedule


@dataclass
class EquityEvent:
    """Represents an equity transaction event in a multi-year timeline."""

    event_date: date
    """Date of the event."""

    event_type: Literal["grant", "exercise", "sale", "vest"]
    """Type of event."""

    grant_id: str
    """Identifier for the equity grant this event belongs to."""

    shares: int
    """Number of shares involved."""

    fmv_per_share: float
    """Fair market value per share at event date."""

    tax_result: EquityCalculationResult | None = None
    """Tax calculation result for this event (if applicable)."""


@dataclass
class EquityGrantTimeline:
    """Represents an equity grant with its timeline of events."""

    grant_id: str
    """Unique identifier for this grant."""

    grant: EquityGrant
    """The equity grant information."""

    vesting: VestingSchedule
    """Vesting schedule for this grant."""

    events: list[EquityEvent] = field(default_factory=list)
    """List of events (exercises, sales) for this grant."""

    cumulative_tax_basis: float = 0.0
    """Cumulative tax basis for this grant."""

    cumulative_amt_basis: float = 0.0
    """Cumulative AMT basis for this grant."""


@dataclass
class YearlyTaxSummary:
    """Tax summary for a single tax year."""

    tax_year: int
    """Tax year."""

    ordinary_income: float = 0.0
    """Total ordinary income for the year."""

    capital_gains: float = 0.0
    """Total capital gains for the year."""

    federal_ordinary_tax: float = 0.0
    """Federal ordinary income tax."""

    federal_capital_gains_tax: float = 0.0
    """Federal capital gains tax."""

    california_ordinary_tax: float = 0.0
    """California ordinary income tax."""

    california_capital_gains_tax: float = 0.0
    """California capital gains tax."""

    federal_amt: float = 0.0
    """Federal AMT liability."""

    california_amt: float = 0.0
    """California AMT liability."""

    total_tax: float = 0.0
    """Total tax liability for the year."""

    amt_credit_carryforward: float = 0.0
    """AMT credit available for carryforward to future years."""

    events: list[EquityEvent] = field(default_factory=list)
    """Equity events that occurred in this tax year."""


@dataclass
class MultiYearHorizon:
    """Multi-year financial planning horizon."""

    start_year: int
    """Starting tax year."""

    end_year: int
    """Ending tax year (inclusive)."""

    grants: list[EquityGrantTimeline] = field(default_factory=list)
    """List of equity grants in the horizon."""

    yearly_summaries: dict[int, YearlyTaxSummary] = field(default_factory=dict)
    """Tax summaries by year."""

    personal_info: PersonalInfo | None = None
    """Personal financial information (may vary by year)."""

    cumulative_net_proceeds: float = 0.0
    """Cumulative net proceeds across all years."""

    cumulative_tax_paid: float = 0.0
    """Cumulative tax paid across all years."""

    amt_credit_balance: float = 0.0
    """Current AMT credit carryforward balance."""


def create_grant_timeline(
    grant_id: str,
    grant: EquityGrant,
    vesting: VestingSchedule,
) -> EquityGrantTimeline:
    """Create a new equity grant timeline.

    Args:
        grant_id: Unique identifier for the grant
        grant: Equity grant information
        vesting: Vesting schedule

    Returns:
        EquityGrantTimeline object
    """
    return EquityGrantTimeline(
        grant_id=grant_id,
        grant=grant,
        vesting=vesting,
        events=[],
    )


def add_exercise_event(
    timeline: EquityGrantTimeline,
    exercise_date: date,
    shares: int,
    fmv_per_share: float,
    tax_result: EquityCalculationResult | None = None,
) -> EquityEvent:
    """Add an exercise event to a grant timeline.

    Args:
        timeline: Grant timeline to add event to
        exercise_date: Date of exercise
        shares: Number of shares exercised
        fmv_per_share: FMV per share at exercise
        tax_result: Optional tax calculation result

    Returns:
        Created EquityEvent
    """
    event = EquityEvent(
        event_date=exercise_date,
        event_type="exercise",
        grant_id=timeline.grant_id,
        shares=shares,
        fmv_per_share=fmv_per_share,
        tax_result=tax_result,
    )
    timeline.events.append(event)
    return event


def add_sale_event(
    timeline: EquityGrantTimeline,
    sale_date: date,
    shares: int,
    fmv_per_share: float,
    tax_result: EquityCalculationResult | None = None,
) -> EquityEvent:
    """Add a sale event to a grant timeline.

    Args:
        timeline: Grant timeline to add event to
        sale_date: Date of sale
        shares: Number of shares sold
        fmv_per_share: FMV per share at sale
        tax_result: Optional tax calculation result

    Returns:
        Created EquityEvent
    """
    event = EquityEvent(
        event_date=sale_date,
        event_type="sale",
        grant_id=timeline.grant_id,
        shares=shares,
        fmv_per_share=fmv_per_share,
        tax_result=tax_result,
    )
    timeline.events.append(event)
    return event


def get_tax_year_for_date(event_date: date) -> int:
    """Get the tax year for a given date.

    Args:
        event_date: Date to get tax year for

    Returns:
        Tax year (calendar year for most cases)
    """
    return event_date.year


def calculate_yearly_summary(
    horizon: MultiYearHorizon,
    tax_year: int,
) -> YearlyTaxSummary:
    """Calculate tax summary for a specific year.

    Args:
        horizon: Multi-year horizon
        tax_year: Tax year to summarize

    Returns:
        YearlyTaxSummary for the specified year
    """
    summary = YearlyTaxSummary(tax_year=tax_year)

    # Collect all events for this tax year
    for grant_timeline in horizon.grants:
        for event in grant_timeline.events:
            event_year = get_tax_year_for_date(event.event_date)
            if event_year == tax_year:
                summary.events.append(event)

                # Aggregate tax information from event results
                if event.tax_result:
                    summary.ordinary_income += event.tax_result.ordinary_income_recognized
                    summary.capital_gains += event.tax_result.capital_gain_recognized
                    summary.federal_ordinary_tax += event.tax_result.federal_ordinary_income_tax
                    summary.federal_capital_gains_tax += event.tax_result.federal_capital_gains_tax
                    summary.california_ordinary_tax += (
                        event.tax_result.california_ordinary_income_tax
                    )
                    summary.california_capital_gains_tax += (
                        event.tax_result.california_capital_gains_tax
                    )
                    summary.federal_amt += event.tax_result.federal_amt_due
                    summary.california_amt += event.tax_result.california_amt_due

    # Calculate total tax
    summary.total_tax = (
        summary.federal_ordinary_tax
        + summary.federal_capital_gains_tax
        + summary.california_ordinary_tax
        + summary.california_capital_gains_tax
        + summary.federal_amt
        + summary.california_amt
    )

    # Calculate AMT credit carryforward
    # Simplified: if federal AMT > regular tax, credit = difference
    # Full implementation would track actual AMT credit rules
    if summary.federal_amt > 0:
        regular_tax = summary.federal_ordinary_tax + summary.federal_capital_gains_tax
        if summary.federal_amt > regular_tax:
            summary.amt_credit_carryforward = summary.federal_amt - regular_tax

    return summary


def update_horizon_summaries(horizon: MultiYearHorizon) -> None:
    """Update all yearly summaries in a horizon.

    Args:
        horizon: Multi-year horizon to update
    """
    horizon.yearly_summaries.clear()
    horizon.cumulative_net_proceeds = 0.0
    horizon.cumulative_tax_paid = 0.0

    # Calculate summaries for each year in the horizon
    for year in range(horizon.start_year, horizon.end_year + 1):
        summary = calculate_yearly_summary(horizon, year)
        horizon.yearly_summaries[year] = summary
        horizon.cumulative_tax_paid += summary.total_tax

    # Calculate cumulative net proceeds from all events
    for grant_timeline in horizon.grants:
        for event in grant_timeline.events:
            if event.tax_result:
                horizon.cumulative_net_proceeds += event.tax_result.net_proceeds
