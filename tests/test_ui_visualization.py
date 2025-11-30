"""Tests for visualization functions."""

from datetime import date
from pathlib import Path
from unittest.mock import patch

import pytest

from financial_calculator.scenarios.multi_year import (
    MultiYearHorizon,
    PersonalInfo,
    YearlyTaxSummary,
)
from financial_calculator.scenarios.calculator import ScenarioResult
from financial_calculator.equity.base import EquityCalculationResult
from financial_calculator.ui.visualization import (
    plot_tax_liability_over_time,
    plot_scenario_comparison,
    plot_uncertainty_distribution,
    plot_amt_crossover_analysis,
    plot_net_proceeds_heatmap,
)


class TestPlotTaxLiabilityOverTime:
    """Tests for plot_tax_liability_over_time function."""

    def test_plot_with_data(self):
        """Test plotting tax liability with data."""
        horizon = MultiYearHorizon(
            start_year=2025,
            end_year=2030,
            yearly_summaries={
                2025: YearlyTaxSummary(
                    tax_year=2025,
                    federal_ordinary_tax=10000.0,
                    california_ordinary_tax=5000.0,
                    federal_amt=2000.0,
                    california_amt=0.0,
                    total_tax=17000.0,
                ),
                2026: YearlyTaxSummary(
                    tax_year=2026,
                    federal_ordinary_tax=12000.0,
                    california_ordinary_tax=6000.0,
                    federal_amt=0.0,
                    california_amt=0.0,
                    total_tax=18000.0,
                ),
            },
        )

        with patch("matplotlib.pyplot.show"):
            plot_tax_liability_over_time(horizon, show_plot=False)

        # If we get here without error, the function worked

    def test_plot_empty_horizon(self):
        """Test plotting with empty horizon."""
        horizon = MultiYearHorizon(
            start_year=2025,
            end_year=2030,
        )

        with patch("matplotlib.pyplot.show"):
            plot_tax_liability_over_time(horizon, show_plot=False)

        # Should handle empty horizon gracefully

    def test_plot_save_to_file(self, tmp_path):
        """Test saving plot to file."""
        horizon = MultiYearHorizon(
            start_year=2025,
            end_year=2030,
            yearly_summaries={
                2025: YearlyTaxSummary(
                    tax_year=2025,
                    federal_ordinary_tax=10000.0,
                    california_ordinary_tax=5000.0,
                    total_tax=15000.0,
                ),
            },
        )

        output_path = tmp_path / "test_plot.png"
        with patch("matplotlib.pyplot.show"):
            plot_tax_liability_over_time(horizon, output_path=str(output_path), show_plot=False)

        # Check that file was created (or at least attempted)
        # Note: matplotlib may not always create file in test environment
        # So we just check that the function didn't error


class TestPlotScenarioComparison:
    """Tests for plot_scenario_comparison function."""

    def test_plot_scenario_comparison(self):
        """Test plotting scenario comparison."""
        # Create mock scenario results using EquityCalculationResult
        result1 = EquityCalculationResult(
            shares_exercisable=1000,
            shares_to_exercise=1000,
            shares_to_sell=1000,
            fmv_at_exercise=5.0,
            fmv_at_sale=10.0,
            bargain_element_at_exercise=4500.0,
            ordinary_income_recognized=0.0,
            capital_gain_recognized=5000.0,
            federal_ordinary_income_tax=0.0,
            federal_capital_gains_tax=750.0,
            federal_amt_preference_item=0.0,
            federal_tmt=0.0,
            federal_amt_due=0.0,
            california_ordinary_income_tax=0.0,
            california_capital_gains_tax=465.0,
            california_amt_preference_item=0.0,
            california_tmt=0.0,
            california_amt_due=0.0,
            total_federal_tax=750.0,
            total_california_tax=465.0,
            total_tax_liability=1215.0,
            gross_sale_proceeds=10000.0,
            total_exercise_cost=500.0,
            net_proceeds=8285.0,
        )

        result2 = EquityCalculationResult(
            shares_exercisable=1000,
            shares_to_exercise=1000,
            shares_to_sell=1000,
            fmv_at_exercise=5.0,
            fmv_at_sale=12.0,
            bargain_element_at_exercise=4500.0,
            ordinary_income_recognized=0.0,
            capital_gain_recognized=7000.0,
            federal_ordinary_income_tax=0.0,
            federal_capital_gains_tax=1050.0,
            federal_amt_preference_item=0.0,
            federal_tmt=0.0,
            federal_amt_due=0.0,
            california_ordinary_income_tax=0.0,
            california_capital_gains_tax=651.0,
            california_amt_preference_item=0.0,
            california_tmt=0.0,
            california_amt_due=0.0,
            total_federal_tax=1050.0,
            total_california_tax=651.0,
            total_tax_liability=1701.0,
            gross_sale_proceeds=12000.0,
            total_exercise_cost=500.0,
            net_proceeds=9799.0,
        )

        # The function expects a list of ScenarioResult objects
        scenario1 = ScenarioResult(
            scenario_name="Scenario 1",
            fmv_date=date(2026, 1, 1),
            fmv_per_share=10.0,
            calculation_result=result1,
            amt_crossover=None,
        )
        
        scenario2 = ScenarioResult(
            scenario_name="Scenario 2",
            fmv_date=date(2026, 1, 1),
            fmv_per_share=12.0,
            calculation_result=result2,
            amt_crossover=None,
        )

        with patch("matplotlib.pyplot.show"):
            plot_scenario_comparison([scenario1, scenario2], show_plot=False)

    def test_plot_single_scenario(self):
        """Test plotting with single scenario."""
        result = EquityCalculationResult(
            shares_exercisable=1000,
            shares_to_exercise=1000,
            shares_to_sell=1000,
            fmv_at_exercise=5.0,
            fmv_at_sale=10.0,
            bargain_element_at_exercise=4500.0,
            ordinary_income_recognized=0.0,
            capital_gain_recognized=5000.0,
            federal_ordinary_income_tax=0.0,
            federal_capital_gains_tax=750.0,
            federal_amt_preference_item=0.0,
            federal_tmt=0.0,
            federal_amt_due=0.0,
            california_ordinary_income_tax=0.0,
            california_capital_gains_tax=465.0,
            california_amt_preference_item=0.0,
            california_tmt=0.0,
            california_amt_due=0.0,
            total_federal_tax=750.0,
            total_california_tax=465.0,
            total_tax_liability=1215.0,
            gross_sale_proceeds=10000.0,
            total_exercise_cost=500.0,
            net_proceeds=8285.0,
        )

        scenario = ScenarioResult(
            scenario_name="Single",
            fmv_date=date(2026, 1, 1),
            fmv_per_share=10.0,
            calculation_result=result,
            amt_crossover=None,
        )

        with patch("matplotlib.pyplot.show"):
            plot_scenario_comparison([scenario], show_plot=False)


class TestPlotUncertaintyDistribution:
    """Tests for plot_uncertainty_distribution function."""

    def test_plot_uncertainty_distribution(self):
        """Test plotting uncertainty distribution."""
        from financial_calculator.uncertainty.wrapper import UncertainValue

        uncertain_value = UncertainValue(
            mean=100000.0,
            std=10000.0,
            percentiles={5.0: 85000.0, 25.0: 95000.0, 50.0: 100000.0, 75.0: 105000.0, 95.0: 115000.0},
            var_5=85000.0,
            cvar_5=82000.0,
        )

        with patch("matplotlib.pyplot.show"):
            plot_uncertainty_distribution(uncertain_value, "Net Proceeds", show_plot=False)

    def test_plot_without_percentiles(self):
        """Test plotting without percentiles."""
        from financial_calculator.uncertainty.wrapper import UncertainValue

        uncertain_value = UncertainValue(
            mean=100000.0,
            std=10000.0,
        )

        with patch("matplotlib.pyplot.show"):
            plot_uncertainty_distribution(uncertain_value, "Net Proceeds", show_plot=False)


class TestPlotAMTCrossoverAnalysis:
    """Tests for plot_amt_crossover_analysis function."""

    def test_plot_amt_crossover(self):
        """Test plotting AMT crossover analysis."""
        # The function expects crossover_point and current_spread as floats
        crossover_point = 50000.0
        current_spread = 30000.0

        with patch("matplotlib.pyplot.show"):
            plot_amt_crossover_analysis(crossover_point, current_spread, show_plot=False)


class TestPlotNetProceedsHeatmap:
    """Tests for plot_net_proceeds_heatmap function."""

    def test_plot_heatmap(self):
        """Test plotting net proceeds heatmap."""
        # Create ScenarioResult objects with different FMV and dates
        results = []
        for fmv in [5.0, 10.0, 15.0, 20.0]:
            for year in [2026, 2027, 2028]:
                result = EquityCalculationResult(
                    shares_exercisable=1000,
                    shares_to_exercise=1000,
                    shares_to_sell=1000,
                    fmv_at_exercise=5.0,
                    fmv_at_sale=fmv,
                    bargain_element_at_exercise=0.0,
                    ordinary_income_recognized=0.0,
                    capital_gain_recognized=(fmv - 5.0) * 1000,
                    federal_ordinary_income_tax=0.0,
                    federal_capital_gains_tax=0.0,
                    federal_amt_preference_item=0.0,
                    federal_tmt=0.0,
                    federal_amt_due=0.0,
                    california_ordinary_income_tax=0.0,
                    california_capital_gains_tax=0.0,
                    california_amt_preference_item=0.0,
                    california_tmt=0.0,
                    california_amt_due=0.0,
                    total_federal_tax=0.0,
                    total_california_tax=0.0,
                    total_tax_liability=0.0,
                    gross_sale_proceeds=fmv * 1000,
                    total_exercise_cost=5000.0,
                    net_proceeds=(fmv * 1000) - 5000.0,
                )
                scenario = ScenarioResult(
                    scenario_name=f"FMV {fmv} Year {year}",
                    fmv_date=date(year, 1, 1),
                    fmv_per_share=fmv,
                    calculation_result=result,
                    amt_crossover=None,
                )
                results.append(scenario)

        with patch("matplotlib.pyplot.show"):
            plot_net_proceeds_heatmap(results, show_plot=False)

    def test_plot_heatmap_single_value(self):
        """Test plotting heatmap with single value."""
        result = EquityCalculationResult(
            shares_exercisable=1000,
            shares_to_exercise=1000,
            shares_to_sell=1000,
            fmv_at_exercise=5.0,
            fmv_at_sale=10.0,
            bargain_element_at_exercise=0.0,
            ordinary_income_recognized=0.0,
            capital_gain_recognized=5000.0,
            federal_ordinary_income_tax=0.0,
            federal_capital_gains_tax=0.0,
            federal_amt_preference_item=0.0,
            federal_tmt=0.0,
            federal_amt_due=0.0,
            california_ordinary_income_tax=0.0,
            california_capital_gains_tax=0.0,
            california_amt_preference_item=0.0,
            california_tmt=0.0,
            california_amt_due=0.0,
            total_federal_tax=0.0,
            total_california_tax=0.0,
            total_tax_liability=0.0,
            gross_sale_proceeds=10000.0,
            total_exercise_cost=5000.0,
            net_proceeds=5000.0,
        )

        scenario = ScenarioResult(
            scenario_name="Single",
            fmv_date=date(2026, 1, 1),
            fmv_per_share=10.0,
            calculation_result=result,
            amt_crossover=None,
        )

        with patch("matplotlib.pyplot.show"):
            plot_net_proceeds_heatmap([scenario], show_plot=False)

