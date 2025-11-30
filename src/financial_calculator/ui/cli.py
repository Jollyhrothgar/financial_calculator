"""Command-line interface for financial calculator."""

import argparse
import json
import sys
from pathlib import Path
from typing import Optional

from financial_calculator.scenarios.calculator import (
    calculate_multiple_scenarios,
    calculate_scenario,
)
from financial_calculator.scenarios.models import Scenario
from financial_calculator.ui.config import create_scenario_from_config, load_config_file
from financial_calculator.ui.input import create_scenario_from_dict
from financial_calculator.ui.output import (
    format_amt_insights,
    format_calculation_result,
    format_scenario_comparison,
    format_scenario_result,
)


def create_parser() -> argparse.ArgumentParser:
    """Create the argument parser for CLI.

    Returns:
        Configured ArgumentParser
    """
    parser = argparse.ArgumentParser(
        description="Financial calculator for equity compensation tax planning",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    subparsers = parser.add_subparsers(dest="command", help="Command to execute")

    # Calculate command
    calc_parser = subparsers.add_parser("calculate", help="Calculate tax for a single scenario")
    calc_parser.add_argument("--config", "-c", type=str, help="Path to configuration file (JSON)")
    calc_parser.add_argument(
        "--output-format",
        choices=["text", "json"],
        default="text",
        help="Output format (default: text)",
    )
    calc_parser.add_argument(
        "--show-amt-insights",
        action="store_true",
        help="Show AMT insights and recommendations",
    )

    # Scenario command (multiple FMV scenarios)
    scenario_parser = subparsers.add_parser(
        "scenarios", help="Calculate multiple scenarios with different FMV values"
    )
    scenario_parser.add_argument(
        "--config", "-c", type=str, required=True, help="Path to configuration file (JSON)"
    )
    scenario_parser.add_argument(
        "--output-format",
        choices=["text", "json", "csv"],
        default="text",
        help="Output format (default: text)",
    )

    # Interactive command
    interactive_parser = subparsers.add_parser(
        "interactive", help="Interactive mode for entering scenario data"
    )
    interactive_parser.add_argument(
        "--output-format",
        choices=["text", "json"],
        default="text",
        help="Output format (default: text)",
    )

    return parser


# load_config removed - use load_config_file from ui.config instead


def interactive_input() -> dict:
    """Collect input interactively from user.

    Returns:
        Dictionary containing scenario data
    """
    print("Financial Calculator - Interactive Mode")
    print("=" * 60)
    print()

    data = {}

    # Equity information
    print("Equity Information:")
    data["equity_type"] = input("Equity type (ISO/NSO/RSU) [ISO]: ").strip() or "ISO"
    data["grant_date"] = input("Grant date (YYYY-MM-DD): ").strip()
    data["shares_granted"] = int(input("Shares granted: ").strip())
    data["strike_price"] = float(input("Strike price per share: ").strip())
    data["fmv_at_grant"] = float(input("FMV at grant: ").strip())
    print()

    # Vesting information
    print("Vesting Information:")
    data["vesting_start"] = (
        input(f"Vesting start date (YYYY-MM-DD) [{data['grant_date']}]: ").strip()
        or data["grant_date"]
    )
    data["vesting_years"] = float(input("Vesting period (years) [4.0]: ").strip() or "4.0")
    data["cliff_years"] = float(input("Cliff period (years) [1.0]: ").strip() or "1.0")
    data["vesting_frequency"] = (
        input("Vesting frequency (monthly/quarterly/annual) [monthly]: ").strip() or "monthly"
    )
    print()

    # Exercise information
    print("Exercise Information:")
    data["exercise_date"] = input("Exercise date (YYYY-MM-DD): ").strip()
    data["shares_to_exercise"] = int(
        input(f"Shares to exercise [{data['shares_granted']}]: ").strip()
        or str(data["shares_granted"])
    )
    data["sale_date"] = input("Sale date (YYYY-MM-DD): ").strip()
    data["shares_to_sell"] = int(
        input(f"Shares to sell [{data['shares_to_exercise']}]: ").strip()
        or str(data["shares_to_exercise"])
    )
    data["fmv_at_exercise"] = float(input("FMV at exercise: ").strip())
    data["fmv_at_sale"] = float(input("FMV at sale: ").strip())
    print()

    # Personal information
    print("Personal Information:")
    data["annual_income"] = float(input("Annual income: ").strip())
    data["filing_status"] = (
        input("Filing status (Single/MarriedFilingJointly/HeadOfHousehold) [Single]: ").strip()
        or "Single"
    )
    data["deductions"] = float(input("Deductions [0.0]: ").strip() or "0.0")
    data["salt_deduction"] = float(input("SALT deduction [0.0]: ").strip() or "0.0")
    print()

    return data


def handle_calculate_command(args: argparse.Namespace) -> int:
    """Handle the calculate command.

    Args:
        args: Parsed command-line arguments

    Returns:
        Exit code (0 for success, non-zero for error)
    """
    try:
        # Load scenario data
        if args.config:
            scenario, config = create_scenario_from_config(args.config)
        else:
            print("Error: --config is required for calculate command")
            return 1

        # Extract QSBS parameters from config if present
        qsbs_config = config.get("qsbs", {})
        is_c_corp = qsbs_config.get("is_c_corp", False)
        gross_assets_under_50m = qsbs_config.get("gross_assets_under_50m", False)
        acquired_at_issuance = qsbs_config.get("acquired_at_issuance", False)
        section_83b_election = qsbs_config.get("section_83b_election", False)
        section_83b_election_date = None
        if section_83b_election and "section_83b_election_date" in qsbs_config:
            from financial_calculator.utils.dates import parse_date
            section_83b_election_date = parse_date(qsbs_config["section_83b_election_date"])

        # Calculate
        result = calculate_scenario(
            scenario,
            is_c_corp=is_c_corp,
            gross_assets_under_50m=gross_assets_under_50m,
            acquired_at_issuance=acquired_at_issuance,
            section_83b_election=section_83b_election,
            section_83b_election_date=section_83b_election_date,
        )

        # Output
        if args.output_format == "json":
            # Convert to JSON-serializable format
            output = {
                "net_proceeds": result.net_proceeds,
                "total_tax_liability": result.total_tax_liability,
                "total_federal_tax": result.total_federal_tax,
                "total_california_tax": result.total_california_tax,
                "gross_sale_proceeds": result.gross_sale_proceeds,
                "total_exercise_cost": result.total_exercise_cost,
                "federal_amt_preference_item": result.federal_amt_preference_item,
                "california_amt_preference_item": result.california_amt_preference_item,
                "federal_amt_due": result.federal_amt_due,
                "california_amt_due": result.california_amt_due,
                "ordinary_income_recognized": result.ordinary_income_recognized,
                "capital_gain_recognized": result.capital_gain_recognized,
            }
            print(json.dumps(output, indent=2))
        else:
            print(format_calculation_result(result))
            if args.show_amt_insights:
                print()
                print(format_amt_insights(result))

        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


def handle_scenarios_command(args: argparse.Namespace) -> int:
    """Handle the scenarios command.

    Args:
        args: Parsed command-line arguments

    Returns:
        Exit code (0 for success, non-zero for error)
    """
    try:
        # Load configuration
        config = load_config_file(args.config)

        # Extract base scenario
        # Check if config has nested base_scenario or is flat
        if "base_scenario" in config:
            # Nested structure - extract base_scenario
            base_config = config["base_scenario"]
            # Create a temporary config file structure for create_scenario_from_config
            # We'll create scenario directly from the nested structure
            base_scenario = create_scenario_from_dict(base_config)
            # Extract future FMV scenarios
            future_scenarios = config.get("fmv_scenarios", [])
        else:
            # Flat structure - use entire config as base
            base_scenario, _ = create_scenario_from_config(args.config)
            # Extract future FMV scenarios
            future_scenarios = config.get("future_fmv_scenarios", [])
        
        if not future_scenarios:
            print("Error: 'future_fmv_scenarios' or 'fmv_scenarios' not found in configuration", file=sys.stderr)
            return 1

        # Convert to list of (date, fmv) tuples
        fmv_scenarios = [(scenario["date"], scenario["fmv"]) for scenario in future_scenarios]

        # Calculate
        results = calculate_multiple_scenarios(base_scenario, fmv_scenarios)

        # Output
        if args.output_format == "json":
            output = []
            for result in results:
                output.append(
                    {
                        "scenario_name": result.scenario_name,
                        "fmv_date": result.fmv_date.isoformat() if result.fmv_date else None,
                        "fmv_per_share": result.fmv_per_share,
                        "error": result.error,
                        "net_proceeds": result.calculation_result.net_proceeds
                        if result.calculation_result
                        else None,
                        "total_tax": result.calculation_result.total_tax_liability
                        if result.calculation_result
                        else None,
                    }
                )
            print(json.dumps(output, indent=2))
        elif args.output_format == "csv":
            # CSV output
            print("Scenario,FMV Date,FMV,Net Proceeds,Total Tax,Error")
            for result in results:
                scenario_name = result.scenario_name or "Unnamed"
                fmv_date = result.fmv_date.isoformat() if result.fmv_date else ""
                fmv = result.fmv_per_share or 0.0
                net_proceeds = (
                    result.calculation_result.net_proceeds if result.calculation_result else 0.0
                )
                total_tax = (
                    result.calculation_result.total_tax_liability
                    if result.calculation_result
                    else 0.0
                )
                error = result.error or ""
                print(f"{scenario_name},{fmv_date},{fmv},{net_proceeds},{total_tax},{error}")
        else:
            print(format_scenario_comparison(results))

        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


def handle_interactive_command(args: argparse.Namespace) -> int:
    """Handle the interactive command.

    Args:
        args: Parsed command-line arguments

    Returns:
        Exit code (0 for success, non-zero for error)
    """
    try:
        # Collect input
        data = interactive_input()

        # Create scenario
        scenario = create_scenario_from_dict(data)

        # Calculate
        result = calculate_scenario(scenario)

        # Output
        if args.output_format == "json":
            output = {
                "net_proceeds": result.net_proceeds,
                "total_tax_liability": result.total_tax_liability,
                "total_federal_tax": result.total_federal_tax,
                "total_california_tax": result.total_california_tax,
            }
            print(json.dumps(output, indent=2))
        else:
            print()
            print(format_calculation_result(result))
            print()
            print(format_amt_insights(result))

        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


def main() -> int:
    """Main entry point for CLI.

    Returns:
        Exit code (0 for success, non-zero for error)
    """
    parser = create_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 1

    if args.command == "calculate":
        return handle_calculate_command(args)
    elif args.command == "scenarios":
        return handle_scenarios_command(args)
    elif args.command == "interactive":
        return handle_interactive_command(args)
    else:
        print(f"Unknown command: {args.command}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
