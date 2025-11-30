"""Optimization algorithms for equity compensation planning."""

from dataclasses import dataclass
from datetime import date, timedelta
from typing import Callable, Literal

from financial_calculator.scenarios.calculator import calculate_scenario
from financial_calculator.scenarios.horizon_calculator import (
    MultiYearHorizon,
    calculate_multi_year_horizon,
)
from financial_calculator.scenarios.models import (
    EquityGrant,
    ExerciseScenario,
    PersonalInfo,
    Scenario,
    VestingSchedule,
)


@dataclass
class OptimizationConstraints:
    """Constraints for optimization problems."""

    max_liquidity_per_year: float | None = None
    """Maximum cash available per year for exercise costs."""

    max_total_liquidity: float | None = None
    """Maximum total cash available across all years."""

    min_shares_to_hold: int = 0
    """Minimum number of shares to hold (not sell)."""

    max_shares_to_exercise_per_year: int | None = None
    """Maximum shares to exercise in any single year."""

    exercise_dates: list[date] | None = None
    """Fixed dates when exercise is allowed (None = any date)."""

    sale_dates: list[date] | None = None
    """Fixed dates when sale is allowed (None = any date)."""

    risk_tolerance: Literal["conservative", "moderate", "aggressive"] = "moderate"
    """Risk tolerance level."""

    max_capital_at_risk: float | None = None
    """Maximum capital at risk (for risk-adjusted optimization)."""


@dataclass
class OptimizationResult:
    """Result of an optimization run."""

    optimal_schedule: list[dict]
    """Optimal exercise/sale schedule (list of events)."""

    optimal_value: float
    """Optimal objective function value."""

    objective_name: str
    """Name of the objective function optimized."""

    iterations: int
    """Number of iterations performed."""

    convergence_info: dict
    """Information about convergence."""

    all_candidates: list[dict] | None = None
    """All candidate solutions evaluated (for analysis)."""


class Optimizer:
    """Base optimizer class for equity compensation planning."""

    def __init__(
        self,
        base_scenario: Scenario,
        constraints: OptimizationConstraints,
        horizon_years: int = 5,
    ):
        """Initialize optimizer.

        Args:
            base_scenario: Base scenario with equity grant and personal info
            constraints: Optimization constraints
            horizon_years: Number of years in planning horizon
        """
        self.base_scenario = base_scenario
        self.constraints = constraints
        self.horizon_years = horizon_years

    def maximize_net_proceeds(
        self,
        fmv_scenarios: list[tuple[date, float]] | None = None,
        method: Literal["grid_search", "genetic_algorithm"] = "grid_search",
    ) -> OptimizationResult:
        """Maximize net proceeds after taxes.

        Args:
            fmv_scenarios: Optional list of (date, fmv) tuples for future FMV
            method: Optimization method to use

        Returns:
            OptimizationResult with optimal schedule
        """
        if method == "grid_search":
            return self._grid_search_maximize_net_proceeds(fmv_scenarios)
        else:
            raise ValueError(f"Unsupported optimization method: {method}")

    def minimize_tax_burden(
        self,
        fmv_scenarios: list[tuple[date, float]] | None = None,
        method: Literal["grid_search", "genetic_algorithm"] = "grid_search",
    ) -> OptimizationResult:
        """Minimize total tax burden.

        Args:
            fmv_scenarios: Optional list of (date, fmv) tuples for future FMV
            method: Optimization method to use

        Returns:
            OptimizationResult with optimal schedule
        """
        if method == "grid_search":
            return self._grid_search_minimize_tax(fmv_scenarios)
        else:
            raise ValueError(f"Unsupported optimization method: {method}")

    def _grid_search_maximize_net_proceeds(
        self,
        fmv_scenarios: list[tuple[date, float]] | None,
    ) -> OptimizationResult:
        """Grid search to maximize net proceeds.

        This is a simplified implementation that searches over discrete
        exercise/sale dates and share amounts.

        Args:
            fmv_scenarios: Future FMV scenarios

        Returns:
            OptimizationResult
        """
        # Generate candidate schedules
        candidates = self._generate_candidate_schedules(fmv_scenarios)

        best_value = float("-inf")
        best_schedule = None
        all_results = []

        for schedule in candidates:
            try:
                # Evaluate this schedule
                value = self._evaluate_schedule_net_proceeds(schedule, fmv_scenarios)
                all_results.append({"schedule": schedule, "value": value})

                if value > best_value:
                    best_value = value
                    best_schedule = schedule
            except Exception as e:
                # Skip invalid schedules
                continue

        if best_schedule is None:
            raise ValueError("No valid schedules found")

        return OptimizationResult(
            optimal_schedule=best_schedule,
            optimal_value=best_value,
            objective_name="maximize_net_proceeds",
            iterations=len(candidates),
            convergence_info={"method": "grid_search"},
            all_candidates=all_results,
        )

    def _grid_search_minimize_tax(
        self,
        fmv_scenarios: list[tuple[date, float]] | None,
    ) -> OptimizationResult:
        """Grid search to minimize tax burden.

        Args:
            fmv_scenarios: Future FMV scenarios

        Returns:
            OptimizationResult
        """
        # Generate candidate schedules
        candidates = self._generate_candidate_schedules(fmv_scenarios)

        best_value = float("inf")
        best_schedule = None
        all_results = []

        for schedule in candidates:
            try:
                # Evaluate this schedule
                value = self._evaluate_schedule_tax(schedule, fmv_scenarios)
                all_results.append({"schedule": schedule, "value": value})

                if value < best_value:
                    best_value = value
                    best_schedule = schedule
            except Exception as e:
                # Skip invalid schedules
                continue

        if best_schedule is None:
            raise ValueError("No valid schedules found")

        return OptimizationResult(
            optimal_schedule=best_schedule,
            optimal_value=best_value,
            objective_name="minimize_tax_burden",
            iterations=len(candidates),
            convergence_info={"method": "grid_search"},
            all_candidates=all_results,
        )

    def _generate_candidate_schedules(
        self,
        fmv_scenarios: list[tuple[date, float]] | None,
    ) -> list[list[dict]]:
        """Generate candidate exercise/sale schedules.

        This is a simplified implementation that generates a small set of
        candidate schedules. A full implementation would use more sophisticated
        search strategies.

        Args:
            fmv_scenarios: Future FMV scenarios

        Returns:
            List of candidate schedules (each schedule is a list of events)
        """
        candidates = []

        # Get base dates
        grant_date = self.base_scenario.equity.grant_date
        vesting_start = self.base_scenario.vesting.start_date
        shares_granted = self.base_scenario.equity.shares_granted

        # Generate dates for exercise/sale
        # Simple strategy: try exercising at different points after vesting
        exercise_dates = []
        if self.constraints.exercise_dates:
            exercise_dates = self.constraints.exercise_dates
        else:
            # Generate dates at 6-month intervals after vesting
            current_date = vesting_start
            end_date = grant_date + timedelta(days=365 * self.horizon_years)
            while current_date <= end_date:
                exercise_dates.append(current_date)
                current_date += timedelta(days=180)  # 6 months

        # Generate share amounts to exercise
        # Try different percentages of vested shares
        share_amounts = []
        if shares_granted <= 1000:
            share_amounts = [shares_granted]
        else:
            # Try 25%, 50%, 75%, 100% of granted shares
            share_amounts = [
                int(shares_granted * 0.25),
                int(shares_granted * 0.50),
                int(shares_granted * 0.75),
                shares_granted,
            ]

        # Generate candidate schedules
        for exercise_date in exercise_dates[:5]:  # Limit to first 5 dates
            for shares_to_exercise in share_amounts:
                # Sale date: 1 year after exercise (for long-term capital gains)
                sale_date = exercise_date + timedelta(days=365)

                # Get FMV from scenarios or use base
                fmv_at_exercise = self._get_fmv_at_date(exercise_date, fmv_scenarios)
                fmv_at_sale = self._get_fmv_at_date(sale_date, fmv_scenarios)

                schedule = [
                    {
                        "type": "exercise",
                        "date": exercise_date,
                        "shares": shares_to_exercise,
                        "fmv": fmv_at_exercise,
                    },
                    {
                        "type": "sale",
                        "date": sale_date,
                        "shares": shares_to_exercise,
                        "fmv": fmv_at_sale,
                    },
                ]

                # Check constraints
                if self._check_schedule_constraints(schedule):
                    candidates.append(schedule)

        return candidates

    def _evaluate_schedule_net_proceeds(
        self,
        schedule: list[dict],
        fmv_scenarios: list[tuple[date, float]] | None,
    ) -> float:
        """Evaluate a schedule and return net proceeds.

        Args:
            schedule: List of events (exercise/sale)
            fmv_scenarios: Future FMV scenarios

        Returns:
            Net proceeds (negative if invalid)
        """
        # Find exercise and sale events
        exercise_event = next((e for e in schedule if e["type"] == "exercise"), None)
        sale_event = next((e for e in schedule if e["type"] == "sale"), None)

        if not exercise_event or not sale_event:
            return float("-inf")

        # Create scenario
        scenario = Scenario(
            equity=self.base_scenario.equity,
            vesting=self.base_scenario.vesting,
            exercise=ExerciseScenario(
                exercise_date=exercise_event["date"],
                shares_to_exercise=exercise_event["shares"],
                sale_date=sale_event["date"],
                shares_to_sell=sale_event["shares"],
                fmv_at_exercise=exercise_event["fmv"],
                fmv_at_sale=sale_event["fmv"],
            ),
            personal=self.base_scenario.personal,
        )

        try:
            result = calculate_scenario(scenario)
            return result.net_proceeds
        except Exception:
            return float("-inf")

    def _evaluate_schedule_tax(
        self,
        schedule: list[dict],
        fmv_scenarios: list[tuple[date, float]] | None,
    ) -> float:
        """Evaluate a schedule and return total tax.

        Args:
            schedule: List of events (exercise/sale)
            fmv_scenarios: Future FMV scenarios

        Returns:
            Total tax (positive infinity if invalid)
        """
        # Find exercise and sale events
        exercise_event = next((e for e in schedule if e["type"] == "exercise"), None)
        sale_event = next((e for e in schedule if e["type"] == "sale"), None)

        if not exercise_event or not sale_event:
            return float("inf")

        # Create scenario
        scenario = Scenario(
            equity=self.base_scenario.equity,
            vesting=self.base_scenario.vesting,
            exercise=ExerciseScenario(
                exercise_date=exercise_event["date"],
                shares_to_exercise=exercise_event["shares"],
                sale_date=sale_event["date"],
                shares_to_sell=sale_event["shares"],
                fmv_at_exercise=exercise_event["fmv"],
                fmv_at_sale=sale_event["fmv"],
            ),
            personal=self.base_scenario.personal,
        )

        try:
            result = calculate_scenario(scenario)
            return result.total_tax_liability
        except Exception:
            return float("inf")

    def _get_fmv_at_date(
        self,
        target_date: date,
        fmv_scenarios: list[tuple[date, float]] | None,
    ) -> float:
        """Get FMV at a given date from scenarios or base scenario.

        Args:
            target_date: Date to get FMV for
            fmv_scenarios: Future FMV scenarios

        Returns:
            FMV per share
        """
        if fmv_scenarios:
            # Find closest scenario date
            closest_date = None
            closest_fmv = None
            min_diff = None

            for scenario_date, scenario_fmv in fmv_scenarios:
                diff = abs((target_date - scenario_date).days)
                if min_diff is None or diff < min_diff:
                    min_diff = diff
                    closest_date = scenario_date
                    closest_fmv = scenario_fmv

            if closest_fmv is not None:
                return closest_fmv

        # Fallback to base scenario FMV
        return self.base_scenario.equity.fmv_at_grant

    def _check_schedule_constraints(self, schedule: list[dict]) -> bool:
        """Check if a schedule satisfies constraints.

        Args:
            schedule: Schedule to check

        Returns:
            True if constraints are satisfied
        """
        # Check exercise dates
        if self.constraints.exercise_dates:
            exercise_event = next((e for e in schedule if e["type"] == "exercise"), None)
            if exercise_event:
                if exercise_event["date"] not in self.constraints.exercise_dates:
                    return False

        # Check sale dates
        if self.constraints.sale_dates:
            sale_event = next((e for e in schedule if e["type"] == "sale"), None)
            if sale_event:
                if sale_event["date"] not in self.constraints.sale_dates:
                    return False

        # Check max shares per year
        if self.constraints.max_shares_to_exercise_per_year:
            # Group events by year
            events_by_year: dict[int, int] = {}
            for event in schedule:
                if event["type"] == "exercise":
                    year = event["date"].year
                    events_by_year[year] = events_by_year.get(year, 0) + event["shares"]
                    if events_by_year[year] > self.constraints.max_shares_to_exercise_per_year:
                        return False

        # Check liquidity constraints
        if self.constraints.max_liquidity_per_year:
            # Calculate exercise costs by year
            costs_by_year: dict[int, float] = {}
            for event in schedule:
                if event["type"] == "exercise":
                    year = event["date"].year
                    strike_price = self.base_scenario.equity.strike_price
                    cost = event["shares"] * strike_price
                    costs_by_year[year] = costs_by_year.get(year, 0.0) + cost
                    if costs_by_year[year] > self.constraints.max_liquidity_per_year:
                        return False

        return True
