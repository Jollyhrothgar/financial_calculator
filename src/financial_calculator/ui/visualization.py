"""Visualization and charting for financial calculator results."""

from pathlib import Path
from typing import Optional

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

from financial_calculator.scenarios.calculator import ScenarioResult
from financial_calculator.scenarios.multi_year import MultiYearHorizon, YearlyTaxSummary
from financial_calculator.uncertainty.wrapper import UncertainValue


def plot_tax_liability_over_time(
    horizon: MultiYearHorizon,
    output_path: Optional[str | Path] = None,
    show_plot: bool = True,
) -> None:
    """Plot tax liability over time for a multi-year horizon.

    Args:
        horizon: Multi-year horizon with yearly summaries
        output_path: Optional path to save the plot
        show_plot: Whether to display the plot
    """
    if not horizon.yearly_summaries:
        print("No yearly summaries available for plotting")
        return

    years = sorted(horizon.yearly_summaries.keys())
    federal_taxes = [horizon.yearly_summaries[y].federal_ordinary_tax for y in years]
    california_taxes = [horizon.yearly_summaries[y].california_ordinary_tax for y in years]
    amt_taxes = [
        horizon.yearly_summaries[y].federal_amt + horizon.yearly_summaries[y].california_amt
        for y in years
    ]
    total_taxes = [horizon.yearly_summaries[y].total_tax for y in years]

    fig, ax = plt.subplots(figsize=(10, 6))

    x = np.arange(len(years))
    width = 0.6

    # Stacked bar chart
    ax.bar(x, federal_taxes, width, label="Federal Tax", color="#2E86AB")
    ax.bar(
        x,
        california_taxes,
        width,
        bottom=federal_taxes,
        label="California Tax",
        color="#A23B72",
    )
    ax.bar(
        x,
        amt_taxes,
        width,
        bottom=[f + c for f, c in zip(federal_taxes, california_taxes)],
        label="AMT",
        color="#F18F01",
    )

    ax.set_xlabel("Tax Year")
    ax.set_ylabel("Tax Liability ($)")
    ax.set_title("Tax Liability Over Time")
    ax.set_xticks(x)
    ax.set_xticklabels(years)
    ax.legend()
    ax.grid(axis="y", alpha=0.3)

    plt.tight_layout()

    if output_path:
        plt.savefig(output_path, dpi=300, bbox_inches="tight")
        print(f"Plot saved to {output_path}")

    if show_plot:
        plt.show()
    else:
        plt.close()


def plot_scenario_comparison(
    results: list[ScenarioResult],
    output_path: Optional[str | Path] = None,
    show_plot: bool = True,
) -> None:
    """Plot comparison of multiple scenarios.

    Args:
        results: List of scenario results to compare
        output_path: Optional path to save the plot
        show_plot: Whether to display the plot
    """
    if not results:
        print("No scenarios to plot")
        return

    # Filter out error results
    valid_results = [r for r in results if r.calculation_result and not r.error]

    if not valid_results:
        print("No valid scenarios to plot")
        return

    scenarios = [r.scenario_name or f"Scenario {i + 1}" for i, r in enumerate(valid_results)]
    net_proceeds = [r.calculation_result.net_proceeds for r in valid_results]
    total_taxes = [r.calculation_result.total_tax_liability for r in valid_results]
    fmv_values = [r.fmv_per_share or 0.0 for r in valid_results]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

    # Net proceeds comparison
    x = np.arange(len(scenarios))
    width = 0.35

    ax1.bar(x - width / 2, net_proceeds, width, label="Net Proceeds", color="#06A77D")
    ax1.bar(x + width / 2, total_taxes, width, label="Total Tax", color="#D00000")
    ax1.set_xlabel("Scenario")
    ax1.set_ylabel("Amount ($)")
    ax1.set_title("Net Proceeds vs Tax by Scenario")
    ax1.set_xticks(x)
    ax1.set_xticklabels(scenarios, rotation=45, ha="right")
    ax1.legend()
    ax1.grid(axis="y", alpha=0.3)

    # FMV vs Net Proceeds scatter
    ax2.scatter(fmv_values, net_proceeds, s=100, alpha=0.6, color="#2E86AB")
    ax2.set_xlabel("FMV per Share ($)")
    ax2.set_ylabel("Net Proceeds ($)")
    ax2.set_title("FMV vs Net Proceeds")
    ax2.grid(alpha=0.3)

    # Add labels for each point
    for i, (fmv, net) in enumerate(zip(fmv_values, net_proceeds)):
        ax2.annotate(scenarios[i], (fmv, net), xytext=(5, 5), textcoords="offset points")

    plt.tight_layout()

    if output_path:
        plt.savefig(output_path, dpi=300, bbox_inches="tight")
        print(f"Plot saved to {output_path}")

    if show_plot:
        plt.show()
    else:
        plt.close()


def plot_uncertainty_distribution(
    uncertain_value: UncertainValue,
    label: str = "Value",
    output_path: Optional[str | Path] = None,
    show_plot: bool = True,
) -> None:
    """Plot distribution of an uncertain value.

    Args:
        uncertain_value: UncertainValue to plot
        label: Label for the value
        output_path: Optional path to save the plot
        show_plot: Whether to display the plot
    """
    if uncertain_value.std == 0:
        # Point estimate - show as a single value
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.axvline(uncertain_value.mean, color="#2E86AB", linewidth=2, label=label)
        ax.set_xlabel("Value ($)")
        ax.set_title(f"{label} (Point Estimate)")
        ax.legend()
        ax.grid(alpha=0.3)
    else:
        # Distribution - show as normal distribution approximation
        fig, ax = plt.subplots(figsize=(10, 6))

        # Generate distribution curve
        x = np.linspace(
            uncertain_value.mean - 4 * uncertain_value.std,
            uncertain_value.mean + 4 * uncertain_value.std,
            1000,
        )
        y = np.exp(-0.5 * ((x - uncertain_value.mean) / uncertain_value.std) ** 2) / (
            uncertain_value.std * np.sqrt(2 * np.pi)
        )

        ax.plot(x, y, color="#2E86AB", linewidth=2, label="Distribution")

        # Mark mean
        ax.axvline(uncertain_value.mean, color="#D00000", linestyle="--", label="Mean")

        # Mark confidence intervals
        if uncertain_value.percentiles:
            ci_95 = uncertain_value.ci_95()
            ax.axvline(ci_95[0], color="#F18F01", linestyle=":", label="95% CI Lower")
            ax.axvline(ci_95[1], color="#F18F01", linestyle=":", label="95% CI Upper")

            # Fill confidence interval
            mask = (x >= ci_95[0]) & (x <= ci_95[1])
            ax.fill_between(x[mask], 0, y[mask], alpha=0.3, color="#F18F01")

        ax.set_xlabel("Value ($)")
        ax.set_ylabel("Probability Density")
        ax.set_title(f"{label} Distribution")
        ax.legend()
        ax.grid(alpha=0.3)

    plt.tight_layout()

    if output_path:
        plt.savefig(output_path, dpi=300, bbox_inches="tight")
        print(f"Plot saved to {output_path}")

    if show_plot:
        plt.show()
    else:
        plt.close()


def plot_amt_crossover_analysis(
    crossover_point: float,
    current_spread: float,
    output_path: Optional[str | Path] = None,
    show_plot: bool = True,
) -> None:
    """Plot AMT crossover point analysis.

    Args:
        crossover_point: Maximum spread without triggering AMT
        current_spread: Current ISO spread
        output_path: Optional path to save the plot
        show_plot: Whether to display the plot
    """
    fig, ax = plt.subplots(figsize=(10, 6))

    # Create a simple visualization
    spreads = np.linspace(0, max(crossover_point * 1.5, current_spread * 1.5), 100)
    amt_triggered = spreads > crossover_point

    ax.plot(spreads, amt_triggered.astype(float) * 100, linewidth=2, color="#D00000")
    ax.axvline(crossover_point, color="#2E86AB", linestyle="--", label="Crossover Point")
    ax.axvline(current_spread, color="#F18F01", linestyle=":", label="Current Spread")

    # Fill safe zone
    safe_zone = spreads <= crossover_point
    ax.fill_between(spreads, 0, 100, where=safe_zone, alpha=0.2, color="#06A77D", label="Safe Zone")

    ax.set_xlabel("ISO Spread ($)")
    ax.set_ylabel("AMT Risk (%)")
    ax.set_title("AMT Crossover Point Analysis")
    ax.set_ylim(-5, 105)
    ax.legend()
    ax.grid(alpha=0.3)

    plt.tight_layout()

    if output_path:
        plt.savefig(output_path, dpi=300, bbox_inches="tight")
        print(f"Plot saved to {output_path}")

    if show_plot:
        plt.show()
    else:
        plt.close()


def plot_net_proceeds_heatmap(
    results: list[ScenarioResult],
    x_axis: str = "fmv",
    y_axis: str = "date",
    output_path: Optional[str | Path] = None,
    show_plot: bool = True,
) -> None:
    """Plot net proceeds as a heatmap.

    Args:
        results: List of scenario results
        x_axis: Dimension for x-axis ("fmv" or "date")
        y_axis: Dimension for y-axis ("fmv" or "date")
        output_path: Optional path to save the plot
        show_plot: Whether to display the plot
    """
    if not results:
        print("No scenarios to plot")
        return

    valid_results = [r for r in results if r.calculation_result and not r.error]

    if not valid_results:
        print("No valid scenarios to plot")
        return

    # Extract data
    fmv_values = [r.fmv_per_share or 0.0 for r in valid_results]
    dates = [r.fmv_date.year if r.fmv_date else 0 for r in valid_results]
    net_proceeds = [r.calculation_result.net_proceeds for r in valid_results]

    # Create pivot table for heatmap
    if x_axis == "fmv" and y_axis == "date":
        # Group by FMV and date
        unique_fmv = sorted(set(fmv_values))
        unique_dates = sorted(set(dates))

        heatmap_data = np.zeros((len(unique_dates), len(unique_fmv)))

        for r, fmv, date_val, net in zip(valid_results, fmv_values, dates, net_proceeds):
            i = unique_dates.index(date_val)
            j = unique_fmv.index(fmv)
            heatmap_data[i, j] = net

        fig, ax = plt.subplots(figsize=(12, 8))
        im = ax.imshow(heatmap_data, cmap="RdYlGn", aspect="auto")

        ax.set_xticks(np.arange(len(unique_fmv)))
        ax.set_xticklabels([f"${f:.2f}" for f in unique_fmv], rotation=45, ha="right")
        ax.set_yticks(np.arange(len(unique_dates)))
        ax.set_yticklabels(unique_dates)

        ax.set_xlabel("FMV per Share ($)")
        ax.set_ylabel("Year")
        ax.set_title("Net Proceeds Heatmap")

        # Add colorbar
        cbar = plt.colorbar(im, ax=ax)
        cbar.set_label("Net Proceeds ($)")

    else:
        # Simple scatter plot for other combinations
        fig, ax = plt.subplots(figsize=(10, 6))
        scatter = ax.scatter(fmv_values, net_proceeds, c=net_proceeds, s=100, cmap="RdYlGn")
        ax.set_xlabel("FMV per Share ($)")
        ax.set_ylabel("Net Proceeds ($)")
        ax.set_title("Net Proceeds by FMV")
        plt.colorbar(scatter, ax=ax, label="Net Proceeds ($)")

    plt.tight_layout()

    if output_path:
        plt.savefig(output_path, dpi=300, bbox_inches="tight")
        print(f"Plot saved to {output_path}")

    if show_plot:
        plt.show()
    else:
        plt.close()
