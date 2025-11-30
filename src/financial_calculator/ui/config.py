"""Configuration file parsing and validation."""

import json
from pathlib import Path
from typing import Any

import yaml

from financial_calculator.ui.input import create_scenario_from_dict


def load_config_file(config_path: str) -> dict[str, Any]:
    """Load configuration from JSON or YAML file.

    Args:
        config_path: Path to configuration file

    Returns:
        Dictionary containing configuration

    Raises:
        FileNotFoundError: If config file doesn't exist
        ValueError: If config file format is unsupported or invalid
    """
    path = Path(config_path)

    if not path.exists():
        raise FileNotFoundError(f"Configuration file not found: {config_path}")

    suffix = path.suffix.lower()

    with open(path, "r") as f:
        if suffix in [".json"]:
            return json.load(f)
        elif suffix in [".yaml", ".yml"]:
            try:
                return yaml.safe_load(f)
            except ImportError:
                raise ValueError("YAML support requires PyYAML. Install with: pip install pyyaml")
        else:
            raise ValueError(
                f"Unsupported configuration file format: {suffix}. "
                f"Supported formats: .json, .yaml, .yml"
            )


def validate_config(config: dict[str, Any]) -> None:
    """Validate configuration dictionary.

    Args:
        config: Configuration dictionary to validate

    Raises:
        ValueError: If configuration is invalid
    """
    # Validate top-level sections
    required_sections = ["equity", "vesting", "scenario", "personal"]
    for section in required_sections:
        if section not in config:
            raise ValueError(f"Missing required section: {section}")
        if not isinstance(config[section], dict):
            raise ValueError(f"Section '{section}' must be a dictionary.")

    # Validate fields within equity section
    equity_config = config["equity"]
    required_equity_fields = ["grant_date", "shares_granted", "fmv_at_grant"]
    for field in required_equity_fields:
        if field not in equity_config:
            raise ValueError(f"Missing required field in 'equity' section: {field}")

    # Validate fields within scenario section
    scenario_config = config["scenario"]
    required_scenario_fields = ["exercise_date", "sale_date"]
    for field in required_scenario_fields:
        if field not in scenario_config:
            raise ValueError(f"Missing required field in 'scenario' section: {field}")

    # Validate future_fmv_scenarios if present
    if "future_fmv_scenarios" in config:
        scenarios = config["future_fmv_scenarios"]
        if not isinstance(scenarios, list):
            raise ValueError("future_fmv_scenarios must be a list")

        for i, scenario in enumerate(scenarios):
            if not isinstance(scenario, dict):
                raise ValueError(f"future_fmv_scenarios[{i}] must be a dictionary")

            if "date" not in scenario or "fmv" not in scenario:
                raise ValueError(f"future_fmv_scenarios[{i}] must have 'date' and 'fmv' fields")


def create_scenario_from_config(config_path: str) -> tuple[Any, dict[str, Any]]:
    """Create a Scenario from a configuration file.

    Args:
        config_path: Path to configuration file

    Returns:
        Tuple of (Scenario, full_config_dict)

    Raises:
        FileNotFoundError: If config file doesn't exist
        ValueError: If configuration is invalid
    """
    config = load_config_file(config_path)
    validate_config(config)

    scenario = create_scenario_from_dict(config)

    return scenario, config
