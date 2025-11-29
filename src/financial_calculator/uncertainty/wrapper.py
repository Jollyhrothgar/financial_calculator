"""Wrapper functions to make deterministic calculations uncertainty-aware."""

from dataclasses import dataclass
from typing import Any, Callable, Optional

import numpy as np

from financial_calculator.uncertainty.distributions import Distribution
from financial_calculator.uncertainty.monte_carlo import MonteCarloResult, run_monte_carlo
from financial_calculator.uncertainty.risk_metrics import calculate_statistics


def make_uncertain(
    function: Callable[..., float],
    input_specs: dict[str, Any],
    n_samples: int = 10000,
    random_state: Optional[int] = None,
) -> MonteCarloResult:
    """Make a deterministic function uncertainty-aware.

    This function takes a deterministic calculation function and converts
    inputs that are specified as distributions into probabilistic outputs.

    Args:
        function: Deterministic function to make uncertain
        input_specs: Dictionary mapping parameter names to either:
            - A single value (point estimate)
            - A Distribution object (uncertainty)
        n_samples: Number of Monte Carlo samples
        random_state: Random seed for reproducibility

    Returns:
        MonteCarloResult with output distribution statistics

    Example:
        >>> def calculate_tax(income, rate):
        ...     return income * rate
        >>> result = make_uncertain(
        ...     calculate_tax,
        ...     {
        ...         "income": NormalDistribution(100000, 10000),
        ...         "rate": 0.30  # Point estimate
        ...     }
        ... )
    """
    # Separate point estimates from distributions
    point_estimates: dict[str, float] = {}
    distributions: dict[str, Distribution] = {}

    for param_name, param_value in input_specs.items():
        if isinstance(param_value, Distribution):
            distributions[param_name] = param_value
        elif isinstance(param_value, (int, float)):
            point_estimates[param_name] = float(param_value)
        else:
            raise ValueError(
                f"Parameter {param_name} must be a number or Distribution, got {type(param_value)}"
            )

    # If no distributions, return point estimate
    if not distributions:
        # All inputs are point estimates - evaluate function once
        result_value = function(**input_specs)
        # Create a "distribution" with a single value
        samples = np.array([result_value])
        stats = calculate_statistics(samples)
        return MonteCarloResult(
            samples=samples,
            mean=stats["mean"],
            std=0.0,
            percentiles={p: stats["mean"] for p in [5.0, 25.0, 50.0, 75.0, 95.0]},
            var_5=stats["mean"],
            cvar_5=stats["mean"],
            convergence_info={"n_samples": 1, "n_valid": 1, "n_invalid": 0},
        )

    # Create wrapper function that combines distributions and point estimates
    def wrapped_function(**kwargs):
        # Merge point estimates with sampled values
        all_kwargs = {**point_estimates, **kwargs}
        return function(**all_kwargs)

    # Run Monte Carlo simulation
    return run_monte_carlo(wrapped_function, distributions, n_samples, random_state)


@dataclass
class UncertainValue:
    """Represents a value with uncertainty."""

    mean: float
    """Mean/expected value."""

    std: float
    """Standard deviation."""

    distribution: Optional[Distribution] = None
    """Underlying distribution (if available)."""

    percentiles: Optional[dict[float, float]] = None
    """Percentiles of the distribution."""

    var_5: Optional[float] = None
    """Value at Risk (5th percentile)."""

    cvar_5: Optional[float] = None
    """Conditional Value at Risk."""

    @classmethod
    def from_point_estimate(cls, value: float) -> "UncertainValue":
        """Create an UncertainValue from a point estimate (no uncertainty).

        Args:
            value: Point estimate value

        Returns:
            UncertainValue with zero uncertainty
        """
        return cls(
            mean=value,
            std=0.0,
            percentiles={p: value for p in [5.0, 25.0, 50.0, 75.0, 95.0]},
            var_5=value,
            cvar_5=value,
        )

    @classmethod
    def from_monte_carlo_result(cls, result: MonteCarloResult) -> "UncertainValue":
        """Create an UncertainValue from a Monte Carlo result.

        Args:
            result: MonteCarloResult from uncertainty propagation

        Returns:
            UncertainValue with uncertainty information
        """
        return cls(
            mean=result.mean,
            std=result.std,
            percentiles=result.percentiles,
            var_5=result.var_5,
            cvar_5=result.cvar_5,
        )

    def ci_95(self) -> tuple[float, float]:
        """Get 95% confidence interval.

        Returns:
            Tuple of (lower_bound, upper_bound)
        """
        if self.percentiles:
            return (self.percentiles[5.0], self.percentiles[95.0])
        # Fallback to mean ± 2*std
        return (self.mean - 2 * self.std, self.mean + 2 * self.std)
