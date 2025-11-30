"""Tests for configuration file parsing."""

from pathlib import Path
import tempfile
import pytest

from financial_calculator.ui.config import (
    load_config_file,
    validate_config,
    create_scenario_from_config,
)
from financial_calculator.scenarios.models import Scenario


class TestLoadConfigFile:
    """Tests for load_config_file function."""

    def test_load_yaml_config(self, tmp_path):
        """Test loading a YAML config file."""
        config_file = tmp_path / "test.yaml"
        config_file.write_text("""
equity:
  equity_type: ISO
  grant_date: 2025-01-01
  shares_granted: 10000
  strike_price: 0.50
  fmv_at_grant: 0.50
""")

        config = load_config_file(str(config_file))

        assert "equity" in config
        assert config["equity"]["equity_type"] == "ISO"
        assert config["equity"]["shares_granted"] == 10000

    def test_load_json_config(self, tmp_path):
        """Test loading a JSON config file."""
        import json

        config_file = tmp_path / "test.json"
        config_data = {
            "equity": {
                "equity_type": "ISO",
                "grant_date": "2025-01-01",
                "shares_granted": 10000,
                "strike_price": 0.50,
                "fmv_at_grant": 0.50,
            }
        }
        config_file.write_text(json.dumps(config_data))

        config = load_config_file(str(config_file))

        assert "equity" in config
        assert config["equity"]["equity_type"] == "ISO"

    def test_load_nonexistent_file(self):
        """Test loading a nonexistent file."""
        with pytest.raises(FileNotFoundError):
            load_config_file("nonexistent_file.yaml")

    def test_load_invalid_yaml(self, tmp_path):
        """Test loading invalid YAML."""
        config_file = tmp_path / "invalid.yaml"
        config_file.write_text("invalid: yaml: content: [")

        with pytest.raises((ValueError, Exception)):
            load_config_file(str(config_file))


class TestValidateConfig:
    """Tests for validate_config function."""

    def test_validate_valid_config(self):
        """Test validating a valid config."""
        # validate_config expects nested structure with equity, vesting, scenario, personal sections
        config = {
            "equity": {
                "grant_date": "2025-01-01",
                "shares_granted": 10000,
                "fmv_at_grant": 0.50,
            },
            "vesting": {
                "start_date": "2025-01-01",
                "period_years": 4,
                "cliff_years": 1,
                "frequency": "monthly",
            },
            "scenario": {
                "exercise_date": "2026-06-01",
                "sale_date": "2027-06-01",
            },
            "personal": {
                "annual_income": 200000.0,
                "filing_status": "Single",
                "deductions": 10000.0,
            },
        }

        # Should not raise
        validate_config(config)

    def test_validate_missing_equity(self):
        """Test validating config missing required fields."""
        config = {
            # Missing equity section
            "vesting": {
                "start_date": "2025-01-01",
                "period_years": 4,
                "cliff_years": 1,
                "frequency": "monthly",
            },
            "scenario": {
                "exercise_date": "2026-06-01",
                "sale_date": "2027-06-01",
            },
            "personal": {
                "annual_income": 200000.0,
                "filing_status": "Single",
                "deductions": 10000.0,
            },
        }

        with pytest.raises(ValueError, match="Missing required section"):
            validate_config(config)

    def test_validate_missing_vesting(self):
        """Test validating config missing required fields."""
        config = {
            "equity": {
                "grant_date": "2025-01-01",
                "shares_granted": 10000,
                "fmv_at_grant": 0.50,
            },
            # Missing vesting section
            "scenario": {
                "exercise_date": "2026-06-01",
                "sale_date": "2027-06-01",
            },
            "personal": {
                "annual_income": 200000.0,
                "filing_status": "Single",
                "deductions": 10000.0,
            },
        }

        with pytest.raises(ValueError, match="Missing required section"):
            validate_config(config)


class TestCreateScenarioFromConfig:
    """Tests for create_scenario_from_config function."""

    def test_create_scenario_from_config(self, tmp_path):
        """Test creating scenario from config file."""
        # Create a config file with nested structure
        config_file = tmp_path / "test_config.yaml"
        config_file.write_text("""
equity:
  type: ISO
  grant_date: 2025-01-01
  shares_granted: 10000
  strike_price: 0.50
  fmv_at_grant: 0.50

vesting:
  start_date: 2025-01-01
  period_years: 4
  cliff_years: 1
  frequency: monthly

scenario:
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

        scenario, config = create_scenario_from_config(str(config_file))

        assert isinstance(scenario, Scenario)
        assert scenario.equity.equity_type == "ISO"
        assert scenario.equity.shares_granted == 10000
        assert scenario.vesting.period_years == 4
        assert scenario.personal.annual_income == 200000.0

    def test_create_scenario_with_qsbs(self, tmp_path):
        """Test creating scenario with QSBS parameters."""
        config_file = tmp_path / "test_qsbs_config.yaml"
        config_file.write_text("""
equity:
  type: ISO
  grant_date: 2025-01-01
  shares_granted: 10000
  strike_price: 0.50
  fmv_at_grant: 0.50

vesting:
  start_date: 2025-01-01
  period_years: 4
  cliff_years: 1
  frequency: monthly

scenario:
  exercise_date: 2026-06-01
  shares_to_exercise: 1250
  sale_date: 2030-06-01
  shares_to_sell: 1250
  fmv_at_exercise: 5.00
  fmv_at_sale: 20.00

personal:
  annual_income: 200000.0
  filing_status: Single
  deductions: 10000.0
""")

        scenario, config = create_scenario_from_config(str(config_file))

        assert isinstance(scenario, Scenario)
        # QSBS info would be in the config dict if provided
        # For now, just check that scenario is created

    def test_create_scenario_invalid_dates(self, tmp_path):
        """Test creating scenario with invalid dates."""
        config_file = tmp_path / "invalid_dates_config.yaml"
        config_file.write_text("""
equity:
  type: ISO
  grant_date: 2025-01-01
  shares_granted: 10000
  strike_price: 0.50
  fmv_at_grant: 0.50

vesting:
  start_date: 2025-01-01
  period_years: 4
  cliff_years: 1
  frequency: monthly

scenario:
  exercise_date: 2024-01-01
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

        # Should raise ValueError for invalid date order (exercise before vesting start)
        with pytest.raises(ValueError, match="Exercise date.*must be on or after"):
            create_scenario_from_config(str(config_file))
