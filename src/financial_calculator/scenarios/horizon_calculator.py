"""Multi-year horizon calculation engine."""

from datetime import date
from typing import Literal

from financial_calculator.equity.base import EquityCalculationResult
from financial_calculator.equity.iso import ISOCalculator
from financial_calculator.equity.nso import NSOCalculator
from financial_calculator.equity.rsu import RSUCalculator
from financial_calculator.scenarios.calculator import calculate_scenario
from financial_calculator.scenarios.models import (
    EquityGrant,
    ExerciseScenario,
    PersonalInfo,
    Scenario,
    VestingSchedule,
)
from financial_calculator.scenarios.multi_year import (
    MultiYearHorizon,
    YearlyTaxSummary,
    add_exercise_event,
    add_sale_event,
    create_grant_timeline,
    get_tax_year_for_date,
    update_horizon_summaries,
)
from financial_calculator.utils.dates import get_tax_year


def calculate_multi_year_horizon(
    horizon: MultiYearHorizon,
    # QSBS parameters (optional, can vary by grant)
    qsbs_params: dict[str, dict] | None = None,
    # ISO-specific parameters
    iso_disposition_type: Literal["qualifying", "disqualifying"] = "qualifying",
) -> MultiYearHorizon:
    """Calculate tax implications for a multi-year horizon.
    
    This function processes all events in the horizon, calculates taxes for each,
    and aggregates results by tax year.
    
    Args:
        horizon: Multi-year horizon with grants and events
        qsbs_params: Optional dictionary mapping grant_id to QSBS parameters
        iso_disposition_type: For ISOs, 'qualifying' or 'disqualifying' disposition
        
    Returns:
        Updated horizon with tax results populated
    """
    # Process each grant's events
    for grant_timeline in horizon.grants:
        grant = grant_timeline.grant
        vesting = grant_timeline.vesting
        
        # Get QSBS parameters for this grant (if any)
        grant_qsbs = qsbs_params.get(grant_timeline.grant_id, {}) if qsbs_params else {}
        
        # Process events in chronological order
        sorted_events = sorted(grant_timeline.events, key=lambda e: e.event_date)
        
        for event in sorted_events:
            if event.event_type == "exercise":
                # Calculate taxes for exercise event
                # Note: For ISOs, exercise alone doesn't create tax (unless disqualifying)
                # For NSOs, exercise creates ordinary income
                # For RSUs, vesting creates ordinary income
                pass  # Exercise tax handled at sale for most cases
            
            elif event.event_type == "sale":
                # Find the corresponding exercise event (if any)
                exercise_event = None
                for prev_event in sorted_events:
                    if (
                        prev_event.event_type == "exercise"
                        and prev_event.event_date <= event.event_date
                        and prev_event.grant_id == event.grant_id
                    ):
                        exercise_event = prev_event
                
                # Create a scenario for this exercise/sale
                exercise_date = (
                    exercise_event.event_date if exercise_event else event.event_date
                )
                
                scenario = Scenario(
                    equity=grant,
                    vesting=vesting,
                    exercise=ExerciseScenario(
                        exercise_date=exercise_date,
                        shares_to_exercise=event.shares,
                        sale_date=event.event_date,
                        shares_to_sell=event.shares,
                        fmv_at_exercise=(
                            exercise_event.fmv_per_share
                            if exercise_event
                            else event.fmv_per_share
                        ),
                        fmv_at_sale=event.fmv_per_share,
                    ),
                    personal=horizon.personal_info or PersonalInfo(
                        annual_income=0.0,
                        filing_status="Single",
                        deductions=0.0,
                    ),
                )
                
                # Calculate taxes
                tax_year = get_tax_year(event.event_date)
                
                try:
                    result = calculate_scenario(
                        scenario,
                        is_c_corp=grant_qsbs.get("is_c_corp", False),
                        gross_assets_under_50m=grant_qsbs.get(
                            "gross_assets_under_50m", False
                        ),
                        acquired_at_issuance=grant_qsbs.get(
                            "acquired_at_issuance", False
                        ),
                        section_83b_election=grant_qsbs.get("section_83b_election", False),
                        section_83b_election_date=grant_qsbs.get(
                            "section_83b_election_date"
                        ),
                        disposition_type=iso_disposition_type
                        if grant.equity_type == "ISO"
                        else "qualifying",
                    )
                    
                    # Attach result to event
                    event.tax_result = result
                    
                    # Also attach to exercise event if separate
                    if exercise_event and exercise_event != event:
                        exercise_event.tax_result = result
                
                except Exception as e:
                    # Store error information (could be enhanced)
                    print(f"Error calculating taxes for event {event.event_date}: {e}")
    
    # Update all yearly summaries
    update_horizon_summaries(horizon)
    
    return horizon


def add_equity_refresh(
    horizon: MultiYearHorizon,
    grant_id: str,
    grant: EquityGrant,
    vesting: VestingSchedule,
) -> None:
    """Add a new equity grant (refresh) to the horizon.
    
    Args:
        horizon: Multi-year horizon to add grant to
        grant_id: Unique identifier for the new grant
        grant: Equity grant information
        vesting: Vesting schedule for the grant
    """
    timeline = create_grant_timeline(grant_id, grant, vesting)
    horizon.grants.append(timeline)


def get_horizon_summary(horizon: MultiYearHorizon) -> dict:
    """Get a summary of the multi-year horizon.
    
    Args:
        horizon: Multi-year horizon to summarize
        
    Returns:
        Dictionary with summary statistics
    """
    return {
        "start_year": horizon.start_year,
        "end_year": horizon.end_year,
        "total_grants": len(horizon.grants),
        "total_events": sum(len(g.events) for g in horizon.grants),
        "cumulative_net_proceeds": horizon.cumulative_net_proceeds,
        "cumulative_tax_paid": horizon.cumulative_tax_paid,
        "amt_credit_balance": horizon.amt_credit_balance,
        "years": {
            year: {
                "total_tax": summary.total_tax,
                "ordinary_income": summary.ordinary_income,
                "capital_gains": summary.capital_gains,
                "federal_amt": summary.federal_amt,
                "amt_credit_carryforward": summary.amt_credit_carryforward,
            }
            for year, summary in horizon.yearly_summaries.items()
        },
    }

