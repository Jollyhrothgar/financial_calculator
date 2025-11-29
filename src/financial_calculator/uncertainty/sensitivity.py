"""Sensitivity analysis for uncertainty modeling."""

from dataclasses import dataclass
from typing import Callable, Optional

import numpy as np

from financial_calculator.uncertainty.distributions import Distribution
from financial_calculator.uncertainty.monte_carlo import run_monte_carlo


@dataclass
class SensitivityResult:
    """Result of sensitivity analysis."""

    parameter_names: list[str]
    """List of parameter names analyzed."""

    sensitivity_indices: dict[str, float]
    """Dictionary mapping parameter names to sensitivity indices."""

    ranked_parameters: list[tuple[str, float]]
    """List of (parameter_name, sensitivity) tuples, ranked by sensitivity."""


def one_at_a_time_sensitivity(
    function: Callable[..., float],
    base_values: dict[str, float],
    perturbations: dict[str, float],
) -> SensitivityResult:
    """Perform one-at-a-time sensitivity analysis.

    This method varies each parameter individually while keeping others fixed,
    and measures the impact on the output.

    Args:
        function: Function to analyze
        base_values: Dictionary of base parameter values
        perturbations: Dictionary of perturbation amounts for each parameter
                      (e.g., {"fmv": 1.0} means vary FMV by ±1.0)

    Returns:
        SensitivityResult with sensitivity indices for each parameter
    """
    # Calculate base output
    base_output = function(**base_values)

    sensitivity_indices: dict[str, float] = {}

    for param_name, perturbation in perturbations.items():
        if param_name not in base_values:
            continue

        # Vary parameter up
        values_up = base_values.copy()
        values_up[param_name] = base_values[param_name] + perturbation
        output_up = function(**values_up)

        # Vary parameter down
        values_down = base_values.copy()
        values_down[param_name] = base_values[param_name] - perturbation
        output_down = function(**values_down)

        # Calculate sensitivity as normalized change
        # Sensitivity = (change in output) / (change in input)
        output_change = abs(output_up - output_down)
        input_change = 2 * abs(perturbation)

        if input_change > 0:
            sensitivity = output_change / input_change
        else:
            sensitivity = 0.0

        sensitivity_indices[param_name] = sensitivity

    # Rank parameters by sensitivity
    ranked = sorted(sensitivity_indices.items(), key=lambda x: abs(x[1]), reverse=True)

    return SensitivityResult(
        parameter_names=list(sensitivity_indices.keys()),
        sensitivity_indices=sensitivity_indices,
        ranked_parameters=ranked,
    )


def sobol_sensitivity(
    function: Callable[..., float],
    input_distributions: dict[str, Distribution],
    n_samples: int = 10000,
    random_state: Optional[int] = None,
) -> SensitivityResult:
    """Perform Sobol sensitivity analysis (global sensitivity).

    Sobol indices measure the contribution of each input parameter's uncertainty
    to the output variance. This is a more sophisticated method than one-at-a-time.

    Args:
        function: Function to analyze
        input_distributions: Dictionary mapping parameter names to their distributions
        n_samples: Number of samples for Monte Carlo (should be large for Sobol)
        random_state: Random seed for reproducibility

    Returns:
        SensitivityResult with Sobol sensitivity indices

    Note:
        This is a simplified implementation. Full Sobol analysis requires
        specialized sampling (Sobol sequences) and variance decomposition.
        For now, we use a correlation-based approximation.
    """
    # Simplified Sobol: use correlation between inputs and output
    # Full implementation would use proper Sobol sequences

    # Generate samples
    input_samples: dict[str, np.ndarray] = {}
    for param_name, distribution in input_distributions.items():
        input_samples[param_name] = distribution.sample(n_samples, random_state)

    # Evaluate function
    output_samples = np.zeros(n_samples)
    for i in range(n_samples):
        kwargs = {name: samples[i] for name, samples in input_samples.items()}
        try:
            output_samples[i] = function(**kwargs)
        except Exception:
            output_samples[i] = np.nan

    # Remove NaN values
    valid_mask = ~np.isnan(output_samples)
    output_samples = output_samples[valid_mask]

    if len(output_samples) == 0:
        raise ValueError("All samples resulted in errors")

    # Calculate correlation between each input and output
    sensitivity_indices: dict[str, float] = {}
    for param_name, param_samples in input_samples.items():
        valid_param_samples = param_samples[valid_mask]
        if len(valid_param_samples) > 0:
            # Use absolute correlation as sensitivity measure
            correlation = np.corrcoef(valid_param_samples, output_samples)[0, 1]
            sensitivity_indices[param_name] = abs(correlation) if not np.isnan(correlation) else 0.0
        else:
            sensitivity_indices[param_name] = 0.0

    # Rank parameters by sensitivity
    ranked = sorted(sensitivity_indices.items(), key=lambda x: abs(x[1]), reverse=True)

    return SensitivityResult(
        parameter_names=list(sensitivity_indices.keys()),
        sensitivity_indices=sensitivity_indices,
        ranked_parameters=ranked,
    )
