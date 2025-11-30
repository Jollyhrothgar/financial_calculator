"""Tests for CLI interface."""

from unittest.mock import patch, MagicMock
import pytest
import sys
from io import StringIO

from financial_calculator.ui.cli import main


class TestCLI:
    """Tests for CLI interface."""

    def test_cli_help(self):
        """Test CLI help command."""
        with patch("sys.argv", ["financial-calculator", "--help"]):
            with pytest.raises(SystemExit):
                with patch("sys.stdout", new=StringIO()):
                    main()

    def test_cli_calculate_help(self):
        """Test calculate command help."""
        with patch("sys.argv", ["financial-calculator", "calculate", "--help"]):
            with pytest.raises(SystemExit):
                with patch("sys.stdout", new=StringIO()):
                    main()

    def test_cli_scenarios_help(self):
        """Test scenarios command help."""
        with patch("sys.argv", ["financial-calculator", "scenarios", "--help"]):
            with pytest.raises(SystemExit):
                with patch("sys.stdout", new=StringIO()):
                    main()

    def test_cli_interactive_help(self):
        """Test interactive command help."""
        with patch("sys.argv", ["financial-calculator", "interactive", "--help"]):
            with pytest.raises(SystemExit):
                with patch("sys.stdout", new=StringIO()):
                    main()

    def test_cli_calculate_with_config(self, tmp_path):
        """Test calculate command with config file."""
        # Create a minimal config file
        config_file = tmp_path / "test_config.yaml"
        config_file.write_text("""
equity:
  equity_type: ISO
  grant_date: 2025-01-01
  shares_granted: 10000
  strike_price: 0.50
  fmv_at_grant: 0.50

vesting:
  start_date: 2025-01-01
  period_years: 4
  cliff_years: 1
  frequency: monthly

exercise:
  exercise_date: 2026-06-01
  shares_to_exercise: 1250
  sale_date: 2027-06-01
  shares_to_sell: 1250
  fmv_at_exercise: 5.00
  fmv_at_sale: 10.00

personal:
  annual_income: 200000.0
  filing_status: Single
  deductions: 10000.0
""")

        with patch("sys.argv", ["financial-calculator", "calculate", "--config", str(config_file)]):
            with patch("sys.stdout", new=StringIO()):
                try:
                    main()
                except SystemExit:
                    pass  # Expected if help is shown or command completes

    def test_cli_calculate_with_invalid_config(self, tmp_path):
        """Test calculate command with invalid config file."""
        config_file = tmp_path / "invalid_config.yaml"
        config_file.write_text("invalid: yaml: content: [")

        with patch("sys.argv", ["financial-calculator", "calculate", "--config", str(config_file)]):
            with patch("sys.stderr", new=StringIO()):
                try:
                    main()
                except (SystemExit, Exception):
                    pass  # Expected to fail

    def test_cli_version(self):
        """Test version command."""
        with patch("sys.argv", ["financial-calculator", "--version"]):
            with pytest.raises(SystemExit):
                with patch("sys.stdout", new=StringIO()):
                    main()

