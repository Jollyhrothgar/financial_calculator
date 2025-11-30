"""Output formatting and presentation for financial calculator."""

from typing import Optional

from financial_calculator.equity.base import EquityCalculationResult
from financial_calculator.scenarios.calculator import ScenarioResult
from financial_calculator.uncertainty.wrapper import UncertainValue


def format_currency(value: float) -> str:
    """Format a value as currency.

    Args:
        value: Numeric value to format

    Returns:
        Formatted currency string (e.g., "$123,456.78")
    """
    if value < 0:
        return f"-${abs(value):,.2f}"
    return f"${value:,.2f}"


def format_percentage(value: float, decimals: int = 1) -> str:
    """Format a value as percentage.

    Args:
        value: Numeric value (0.30 for 30%)
        decimals: Number of decimal places

    Returns:
        Formatted percentage string (e.g., "30.0%")
    """
    return f"{value * 100:.{decimals}f}%"


def format_uncertain_value(value: UncertainValue, label: str = "") -> str:
    """Format an UncertainValue with confidence intervals.

    Args:
        value: UncertainValue to format
        label: Optional label for the value

    Returns:
        Formatted string with mean and 95% CI
    """
    mean_str = format_currency(value.mean)
    ci = value.ci_95()
    ci_str = f"[{format_currency(ci[0])}, {format_currency(ci[1])}]"

    if label:
        return f"{label}: {mean_str} (95% CI: {ci_str})"
    return f"{mean_str} (95% CI: {ci_str})"


def format_calculation_result(result: EquityCalculationResult) -> str:
    """Format an EquityCalculationResult as a readable string.

    Args:
        result: Calculation result to format

    Returns:
        Formatted multi-line string
    """
    lines = []
    lines.append("=" * 60)
    lines.append("EQUITY TAX CALCULATION RESULTS")
    lines.append("=" * 60)
    lines.append("")

    # Basic transaction info
    lines.append("Transaction Summary:")
    lines.append(f"  Shares Exercised: {result.shares_to_exercise:,}")
    lines.append(f"  Shares Sold: {result.shares_to_sell:,}")
    lines.append("")

    # Proceeds
    lines.append("Proceeds:")
    lines.append(f"  Gross Proceeds: {format_currency(result.gross_sale_proceeds)}")
    lines.append(f"  Net Proceeds: {format_currency(result.net_proceeds)}")
    lines.append("")

    # Tax breakdown
    lines.append("Tax Liability:")
    lines.append(f"  Federal Tax: {format_currency(result.total_federal_tax)}")
    lines.append(f"  California Tax: {format_currency(result.total_california_tax)}")
    lines.append(f"  Total Tax: {format_currency(result.total_tax_liability)}")
    lines.append("")

    # Tax rates
    if result.gross_sale_proceeds > 0:
        effective_rate = result.total_tax_liability / result.gross_sale_proceeds
        lines.append(f"  Effective Tax Rate: {format_percentage(effective_rate)}")
        lines.append("")

    # AMT information
    if result.federal_amt_preference_item > 0 or result.california_amt_preference_item > 0:
        lines.append("AMT Information:")
        lines.append(
            f"  Federal AMT Preference Items: {format_currency(result.federal_amt_preference_item)}"
        )
        lines.append(
            f"  California AMT Preference Items: {format_currency(result.california_amt_preference_item)}"
        )
        lines.append(f"  Federal AMT: {format_currency(result.federal_amt_due)}")
        lines.append(f"  California AMT: {format_currency(result.california_amt_due)}")
        if result.federal_amt_due > 0 or result.california_amt_due > 0:
            lines.append("  ⚠️  AMT triggered - consider tax planning strategies")
        lines.append("")

    # QSBS information
    if result.qsbs_eligible:
        lines.append("QSBS Information:")
        lines.append(f"  QSBS Eligible: Yes")
        lines.append(f"  Federal Exclusion: {format_currency(result.qsbs_federal_exclusion)}")
        if result.qsbs_california_gap_warning:
            lines.append(
                "  ⚠️  California does not conform to federal QSBS exclusion - "
                "state tax still applies"
            )
        lines.append("")

    # Basis information
    lines.append("Basis Information:")
    lines.append(f"  Exercise Cost: {format_currency(result.total_exercise_cost)}")
    # Note: tax_basis and amt_basis are not directly in EquityCalculationResult
    # They can be calculated from other fields if needed
    lines.append("")

    lines.append("=" * 60)

    return "\n".join(lines)


def format_scenario_result(result: ScenarioResult) -> str:
    """Format a ScenarioResult as a readable string.

    Args:
        result: Scenario result to format

    Returns:
        Formatted multi-line string
    """
    lines = []

    if result.scenario_name:
        lines.append(f"\nScenario: {result.scenario_name}")

    if result.fmv_date and result.fmv_per_share:
        lines.append(f"FMV Date: {result.fmv_date}, FMV: {format_currency(result.fmv_per_share)}")

    if result.error:
        lines.append(f"❌ Error: {result.error}")
    elif result.calculation_result:
        lines.append(format_calculation_result(result.calculation_result))

    if result.amt_crossover is not None:
        lines.append("")
        lines.append(f"AMT Crossover Point: {format_currency(result.amt_crossover)}")
        lines.append("  (Maximum ISO spread that can be exercised without triggering AMT)")

    return "\n".join(lines)


def format_scenario_comparison(results: list[ScenarioResult]) -> str:
    """Format multiple scenario results as a comparison table.

    Args:
        results: List of scenario results to compare

    Returns:
        Formatted comparison table
    """
    if not results:
        return "No scenarios to compare."

    lines = []
    lines.append("=" * 80)
    lines.append("SCENARIO COMPARISON")
    lines.append("=" * 80)
    lines.append("")

    # Table header
    header = f"{'Scenario':<20} {'FMV':<12} {'Net Proceeds':<15} {'Total Tax':<15} {'Tax Rate':<12}"
    lines.append(header)
    lines.append("-" * 80)

    # Table rows
    for result in results:
        if result.error:
            lines.append(
                f"{result.scenario_name or 'N/A':<20} {'ERROR':<12} {'N/A':<15} {'N/A':<15} {'N/A':<12}"
            )
            continue

        if not result.calculation_result:
            continue

        scenario_name = result.scenario_name or "Unnamed"
        fmv = format_currency(result.fmv_per_share or 0.0) if result.fmv_per_share else "N/A"
        net_proceeds = format_currency(result.calculation_result.net_proceeds)
        total_tax = format_currency(result.calculation_result.total_tax_liability)

        if result.calculation_result.gross_sale_proceeds > 0:
            tax_rate = format_percentage(
                result.calculation_result.total_tax_liability
                / result.calculation_result.gross_sale_proceeds
            )
        else:
            tax_rate = "N/A"

        row = f"{scenario_name:<20} {fmv:<12} {net_proceeds:<15} {total_tax:<15} {tax_rate:<12}"
        lines.append(row)

    lines.append("")
    lines.append("=" * 80)

    return "\n".join(lines)


def format_amt_insights(result: EquityCalculationResult) -> str:
    """Format AMT-specific insights and recommendations.

    Args:
        result: Calculation result to analyze

    Returns:
        Formatted insights string
    """
    if result.federal_amt_preference_item == 0 and result.california_amt_preference_item == 0:
        return "No AMT preference items - AMT not applicable."

    lines = []
    lines.append("AMT Analysis:")
    lines.append("")

    if result.federal_amt_due > 0:
        lines.append("⚠️  Federal AMT Triggered")
        lines.append(
            f"   Federal AMT Preference Items: {format_currency(result.federal_amt_preference_item)}"
        )
        lines.append(f"   Federal AMT Due: {format_currency(result.federal_amt_due)}")
        lines.append("")
        lines.append("   Recommendations:")
        lines.append("   - Consider spreading exercise over multiple years")
        lines.append("   - Monitor AMT credit carryforward opportunities")
        lines.append("   - Consult with tax advisor for AMT planning")
        lines.append("")

    if result.california_amt_due > 0:
        lines.append("⚠️  California AMT Triggered")
        lines.append(
            f"   California AMT Preference Items: {format_currency(result.california_amt_preference_item)}"
        )
        lines.append(f"   California AMT Due: {format_currency(result.california_amt_due)}")
        lines.append("")
        lines.append("   Note: California AMT does not provide credit carryforward")
        lines.append("")

    if result.federal_amt_due == 0 and result.california_amt_due == 0:
        lines.append("✓ AMT preference items present but regular tax exceeds AMT")
        lines.append("   No additional AMT liability at this time.")

    return "\n".join(lines)
