"""Tests for multi-year horizon modeling."""

from datetime import date

import pytest

from financial_calculator.scenarios.horizon_calculator import (
    add_equity_refresh,
    calculate_multi_year_horizon,
    get_horizon_summary,
)
from financial_calculator.scenarios.multi_year import (
    EquityEvent,
    EquityGrantTimeline,
    MultiYearHorizon,
    YearlyTaxSummary,
    create_grant_timeline,
)
from financial_calculator.scenarios.models import EquityGrant, PersonalInfo, VestingSchedule


class TestEquityGrantTimeline:
    """Tests for EquityGrantTimeline data model."""

    def test_create_timeline(self):
        """Test creating an equity grant timeline."""
        grant = EquityGrant(
            equity_type="ISO",
            grant_date=date(2025, 1, 1),
            shares_granted=10000,
            strike_price=0.50,
            fmv_at_grant=0.50,
        )
        vesting = VestingSchedule(
            start_date=date(2025, 1, 1),
            period_years=4,
            cliff_years=1,
            frequency="monthly",
        )

        timeline = create_grant_timeline("grant1", grant, vesting)

        assert timeline.grant_id == "grant1"
        assert timeline.grant.shares_granted == 10000
        assert timeline.grant.strike_price == 0.50
        assert len(timeline.events) == 0

    def test_timeline_with_equity_type(self):
        """Test timeline with equity type."""
        grant = EquityGrant(
            equity_type="ISO",
            grant_date=date(2025, 1, 1),
            shares_granted=10000,
            strike_price=0.50,
            fmv_at_grant=0.50,
        )
        vesting = VestingSchedule(
            start_date=date(2025, 1, 1),
            period_years=4,
            cliff_years=1,
            frequency="monthly",
        )

        timeline = create_grant_timeline("grant1", grant, vesting)

        assert timeline.grant.equity_type == "ISO"


class TestEquityEvent:
    """Tests for EquityEvent data model."""

    def test_create_exercise_event(self):
        """Test creating an exercise event."""
        event = EquityEvent(
            event_date=date(2026, 6, 1),
            event_type="exercise",
            grant_id="grant1",
            shares=5000,
            fmv_per_share=5.00,
        )

        assert event.event_date == date(2026, 6, 1)
        assert event.event_type == "exercise"
        assert event.grant_id == "grant1"
        assert event.shares == 5000
        assert event.fmv_per_share == 5.00

    def test_create_sale_event(self):
        """Test creating a sale event."""
        event = EquityEvent(
            event_date=date(2027, 6, 1),
            event_type="sale",
            grant_id="grant1",
            shares=5000,
            fmv_per_share=10.00,
        )

        assert event.event_type == "sale"
        assert event.grant_id == "grant1"
        assert event.shares == 5000


class TestYearlyTaxSummary:
    """Tests for YearlyTaxSummary data model."""

    def test_create_tax_summary(self):
        """Test creating a yearly tax summary."""
        summary = YearlyTaxSummary(
            tax_year=2026,
            ordinary_income=200000.0,
            capital_gains=25000.0,
            federal_ordinary_tax=30000.0,
            federal_capital_gains_tax=3750.0,
            california_ordinary_tax=12000.0,
            california_capital_gains_tax=3000.0,
            total_tax=48750.0,
        )

        assert summary.tax_year == 2026
        assert summary.ordinary_income == 200000.0
        assert summary.total_tax == 48750.0

    def test_tax_summary_with_amt(self):
        """Test tax summary with AMT information."""
        summary = YearlyTaxSummary(
            tax_year=2026,
            ordinary_income=200000.0,
            capital_gains=25000.0,
            federal_ordinary_tax=30000.0,
            federal_capital_gains_tax=3750.0,
            california_ordinary_tax=12000.0,
            california_capital_gains_tax=3000.0,
            federal_amt=5000.0,
            california_amt=2000.0,
            total_tax=55750.0,
            amt_credit_carryforward=3000.0,
        )

        assert summary.federal_amt == 5000.0
        assert summary.amt_credit_carryforward == 3000.0


class TestMultiYearHorizon:
    """Tests for MultiYearHorizon data model."""

    def test_create_horizon(self):
        """Test creating a multi-year horizon."""
        horizon = MultiYearHorizon(
            start_year=2025,
            end_year=2030,
        )

        assert horizon.start_year == 2025
        assert horizon.end_year == 2030
        assert len(horizon.grants) == 0
        assert len(horizon.yearly_summaries) == 0

    def test_horizon_with_grants(self):
        """Test horizon with equity grants."""
        grant = EquityGrant(
            equity_type="ISO",
            grant_date=date(2025, 1, 1),
            shares_granted=10000,
            strike_price=0.50,
            fmv_at_grant=0.50,
        )
        vesting = VestingSchedule(
            start_date=date(2025, 1, 1),
            period_years=4,
            cliff_years=1,
            frequency="monthly",
        )

        timeline = create_grant_timeline("grant1", grant, vesting)

        horizon = MultiYearHorizon(
            start_year=2025,
            end_year=2030,
        )
        horizon.grants.append(timeline)

        assert len(horizon.grants) == 1
        assert horizon.grants[0].grant.shares_granted == 10000


class TestAddEquityRefresh:
    """Tests for adding equity refreshes to a horizon."""

    def test_add_single_refresh(self):
        """Test adding a single equity refresh."""
        horizon = MultiYearHorizon(
            start_year=2025,
            end_year=2030,
        )

        grant = EquityGrant(
            equity_type="ISO",
            grant_date=date(2026, 1, 1),
            shares_granted=5000,
            strike_price=1.00,
            fmv_at_grant=1.00,
        )
        vesting = VestingSchedule(
            start_date=date(2026, 1, 1),
            period_years=4,
            cliff_years=1,
            frequency="monthly",
        )

        add_equity_refresh(horizon, "grant2", grant, vesting)

        # Should add a new grant to the horizon
        assert len(horizon.grants) == 1
        assert horizon.grants[0].grant_id == "grant2"

    def test_add_multiple_refreshes(self):
        """Test adding multiple equity refreshes."""
        horizon = MultiYearHorizon(
            start_year=2025,
            end_year=2030,
        )

        grant1 = EquityGrant(
            equity_type="ISO",
            grant_date=date(2026, 1, 1),
            shares_granted=5000,
            strike_price=1.00,
            fmv_at_grant=1.00,
        )
        vesting1 = VestingSchedule(
            start_date=date(2026, 1, 1),
            period_years=4,
            cliff_years=1,
            frequency="monthly",
        )

        grant2 = EquityGrant(
            equity_type="NSO",
            grant_date=date(2027, 1, 1),
            shares_granted=3000,
            strike_price=2.00,
            fmv_at_grant=2.00,
        )
        vesting2 = VestingSchedule(
            start_date=date(2027, 1, 1),
            period_years=4,
            cliff_years=0,
            frequency="monthly",
        )

        add_equity_refresh(horizon, "grant1", grant1, vesting1)
        add_equity_refresh(horizon, "grant2", grant2, vesting2)

        assert len(horizon.grants) == 2


class TestCalculateMultiYearHorizon:
    """Tests for calculating multi-year horizon."""

    def test_basic_horizon_calculation(self):
        """Test basic multi-year horizon calculation."""
        grant = EquityGrant(
            equity_type="ISO",
            grant_date=date(2025, 1, 1),
            shares_granted=10000,
            strike_price=0.50,
            fmv_at_grant=0.50,
        )
        vesting = VestingSchedule(
            start_date=date(2025, 1, 1),
            period_years=4,
            cliff_years=0,  # No cliff for simpler testing
            frequency="monthly",
        )

        timeline = create_grant_timeline("grant1", grant, vesting)

        # Add events to timeline
        from financial_calculator.scenarios.multi_year import add_exercise_event, add_sale_event

        add_exercise_event(
            timeline,
            exercise_date=date(2026, 6, 1),
            shares=5000,
            fmv_per_share=5.00,
        )
        add_sale_event(
            timeline,
            sale_date=date(2027, 6, 1),
            shares=5000,
            fmv_per_share=10.00,
        )

        horizon = MultiYearHorizon(
            start_year=2025,
            end_year=2030,
            personal_info=PersonalInfo(
                annual_income=200000.0,
                deductions=10000.0,
                filing_status="Single",
            ),
        )
        horizon.grants.append(timeline)

        # Calculate horizon
        result = calculate_multi_year_horizon(horizon)

        assert result.start_year == 2025
        assert result.end_year == 2030
        assert len(result.grants) == 1
        assert len(result.grants[0].events) == 2

    def test_horizon_with_multiple_grants(self):
        """Test horizon calculation with multiple equity grants."""
        grant1 = EquityGrant(
            equity_type="ISO",
            grant_date=date(2025, 1, 1),
            shares_granted=10000,
            strike_price=0.50,
            fmv_at_grant=0.50,
        )
        vesting1 = VestingSchedule(
            start_date=date(2025, 1, 1),
            period_years=4,
            cliff_years=0,
            frequency="monthly",
        )

        grant2 = EquityGrant(
            equity_type="NSO",
            grant_date=date(2026, 1, 1),
            shares_granted=5000,
            strike_price=1.00,
            fmv_at_grant=1.00,
        )
        vesting2 = VestingSchedule(
            start_date=date(2026, 1, 1),
            period_years=4,
            cliff_years=0,
            frequency="monthly",
        )

        timeline1 = create_grant_timeline("grant1", grant1, vesting1)
        timeline2 = create_grant_timeline("grant2", grant2, vesting2)

        from financial_calculator.scenarios.multi_year import add_exercise_event

        add_exercise_event(
            timeline1,
            exercise_date=date(2026, 6, 1),
            shares=5000,
            fmv_per_share=5.00,
        )

        horizon = MultiYearHorizon(
            start_year=2025,
            end_year=2030,
            personal_info=PersonalInfo(
                annual_income=200000.0,
                deductions=10000.0,
                filing_status="Single",
            ),
        )
        horizon.grants.extend([timeline1, timeline2])

        result = calculate_multi_year_horizon(horizon)

        assert len(result.grants) == 2

    def test_horizon_with_yearly_summaries(self):
        """Test that horizon includes yearly tax summaries."""
        grant = EquityGrant(
            equity_type="ISO",
            grant_date=date(2025, 1, 1),
            shares_granted=10000,
            strike_price=0.50,
            fmv_at_grant=0.50,
        )
        vesting = VestingSchedule(
            start_date=date(2025, 1, 1),
            period_years=4,
            cliff_years=0,
            frequency="monthly",
        )

        timeline = create_grant_timeline("grant1", grant, vesting)

        from financial_calculator.scenarios.multi_year import add_exercise_event

        add_exercise_event(
            timeline,
            exercise_date=date(2026, 6, 1),
            shares=5000,
            fmv_per_share=5.00,
        )

        horizon = MultiYearHorizon(
            start_year=2025,
            end_year=2027,
            personal_info=PersonalInfo(
                annual_income=200000.0,
                deductions=10000.0,
                filing_status="Single",
            ),
        )
        horizon.grants.append(timeline)

        result = calculate_multi_year_horizon(horizon)

        # Should have yearly summaries (may be empty if no sales occurred)
        assert isinstance(result.yearly_summaries, dict)
        assert result.start_year == 2025
        assert result.end_year == 2027


class TestGetHorizonSummary:
    """Tests for getting horizon summary statistics."""

    def test_get_summary_for_single_year(self):
        """Test getting summary for a single year horizon."""
        grant = EquityGrant(
            equity_type="ISO",
            grant_date=date(2025, 1, 1),
            shares_granted=10000,
            strike_price=0.50,
            fmv_at_grant=0.50,
        )
        vesting = VestingSchedule(
            start_date=date(2025, 1, 1),
            period_years=4,
            cliff_years=0,
            frequency="monthly",
        )

        timeline = create_grant_timeline("grant1", grant, vesting)

        from financial_calculator.scenarios.multi_year import add_exercise_event

        add_exercise_event(
            timeline,
            exercise_date=date(2025, 6, 1),
            shares=5000,
            fmv_per_share=5.00,
        )

        horizon = MultiYearHorizon(
            start_year=2025,
            end_year=2025,
            personal_info=PersonalInfo(
                annual_income=200000.0,
                deductions=10000.0,
                filing_status="Single",
            ),
        )
        horizon.grants.append(timeline)

        result = calculate_multi_year_horizon(horizon)
        summary = get_horizon_summary(result)

        # Should return a summary dictionary
        assert summary is not None
        assert isinstance(summary, dict)
        assert "start_year" in summary
        assert "end_year" in summary

    def test_get_summary_with_taxes(self):
        """Test getting summary that includes tax information."""
        grant = EquityGrant(
            equity_type="ISO",
            grant_date=date(2025, 1, 1),
            shares_granted=10000,
            strike_price=0.50,
            fmv_at_grant=0.50,
        )
        vesting = VestingSchedule(
            start_date=date(2025, 1, 1),
            period_years=4,
            cliff_years=0,
            frequency="monthly",
        )

        timeline = create_grant_timeline("grant1", grant, vesting)

        from financial_calculator.scenarios.multi_year import add_exercise_event, add_sale_event

        add_exercise_event(
            timeline,
            exercise_date=date(2025, 6, 1),
            shares=5000,
            fmv_per_share=5.00,
        )
        add_sale_event(
            timeline,
            sale_date=date(2026, 6, 1),
            shares=5000,
            fmv_per_share=10.00,
        )

        horizon = MultiYearHorizon(
            start_year=2025,
            end_year=2026,
            personal_info=PersonalInfo(
                annual_income=200000.0,
                deductions=10000.0,
                filing_status="Single",
            ),
        )
        horizon.grants.append(timeline)

        result = calculate_multi_year_horizon(horizon)
        summary = get_horizon_summary(result)

        # Should have summary information
        assert summary is not None
        assert isinstance(summary, dict)
        assert "cumulative_tax_paid" in summary
        assert "cumulative_net_proceeds" in summary

    def test_get_summary_with_multiple_years(self):
        """Test getting summary for multiple years."""
        grant = EquityGrant(
            equity_type="ISO",
            grant_date=date(2025, 1, 1),
            shares_granted=10000,
            strike_price=0.50,
            fmv_at_grant=0.50,
        )
        vesting = VestingSchedule(
            start_date=date(2025, 1, 1),
            period_years=4,
            cliff_years=0,
            frequency="monthly",
        )

        timeline = create_grant_timeline("grant1", grant, vesting)

        horizon = MultiYearHorizon(
            start_year=2025,
            end_year=2030,
            personal_info=PersonalInfo(
                annual_income=200000.0,
                deductions=10000.0,
                filing_status="Single",
            ),
        )
        horizon.grants.append(timeline)

        result = calculate_multi_year_horizon(horizon)
        summary = get_horizon_summary(result)

        # Should have summary for the full horizon
        assert summary is not None
        assert isinstance(summary, dict)
        assert summary["start_year"] == 2025
        assert summary["end_year"] == 2030
