"""Monte Carlo simulation engine for uncertainty propagation."""

from dataclasses import dataclass
from typing import Any, Callable, Optional

import numpy as np

from financial_calculator.uncertainty.distributions import Distribution
from financial_calculator.uncertainty.risk_metrics import calculate_statistics


@dataclass
class MonteCarloResult:
    """Result of a Monte Carlo simulation."""

    samples: np.ndarray
    """Array of output samples."""

    mean: float
    """Mean of output distribution."""

    std: float
    """Standard deviation of output distribution."""

    percentiles: dict[float, float]
    """Dictionary mapping percentile to value."""

    var_5: float
    """Value at Risk (5th percentile)."""

    cvar_5: float
    """Conditional Value at Risk (expected value in worst 5%)."""

    convergence_info: dict[str, Any]
    """Information about convergence (sample size, etc.)."""


def run_monte_carlo(
    function: Callable[..., float],
    input_distributions: dict[str, Distribution],
    n_samples: int = 10000,
    random_state: Optional[int] = None,
    check_convergence: bool = True,
) -> MonteCarloResult:
    """Run Monte Carlo simulation to propagate uncertainty through a function.

    Args:
        function: Function to evaluate (takes keyword arguments matching distribution names)
        input_distributions: Dictionary mapping parameter names to their distributions
        n_samples: Number of Monte Carlo samples to generate
        random_state: Random seed for reproducibility
        check_convergence: Whether to check for convergence (future enhancement)

    Returns:
        MonteCarloResult with output distribution statistics

    Example:
        >>> def calculate_net_proceeds(fmv, shares, tax_rate):
        ...     return fmv * shares * (1 - tax_rate)
        >>> fmv_dist = NormalDistribution(10.0, 2.0)
        >>> shares_dist = UniformDistribution(1000, 5000)
        >>> tax_dist = NormalDistribution(0.30, 0.05)
        >>> result = run_monte_carlo(
        ...     calculate_net_proceeds,
        ...     {"fmv": fmv_dist, "shares": shares_dist, "tax_rate": tax_dist},
        ...     n_samples=10000
        ... )
    """
    if n_samples <= 0:
        raise ValueError("n_samples must be positive")

    # Set random seed if provided
    if random_state is not None:
        np.random.seed(random_state)

    # Generate samples for each input distribution
    input_samples: dict[str, np.ndarray] = {}
    for param_name, distribution in input_distributions.items():
        input_samples[param_name] = distribution.sample(n_samples, random_state)

    # Evaluate function for each sample
    output_samples = np.zeros(n_samples)
    for i in range(n_samples):
        # Extract i-th sample from each distribution
        kwargs = {name: samples[i] for name, samples in input_samples.items()}
        try:
            output_samples[i] = function(**kwargs)
        except Exception as e:
            # Handle errors in function evaluation
            # For now, set to NaN - could be improved with better error handling
            output_samples[i] = np.nan

    # Remove NaN values
    valid_samples = output_samples[~np.isnan(output_samples)]

    if len(valid_samples) == 0:
        raise ValueError("All Monte Carlo samples resulted in errors")

    # Calculate statistics
    stats = calculate_statistics(valid_samples)

    # Convergence info (basic for now)
    convergence_info = {
        "n_samples": n_samples,
        "n_valid": len(valid_samples),
        "n_invalid": n_samples - len(valid_samples),
    }

    return MonteCarloResult(
        samples=valid_samples,
        mean=stats["mean"],
        std=stats["std"],
        percentiles=stats["percentiles"],
        var_5=stats["var_5"],
        cvar_5=stats["cvar_5"],
        convergence_info=convergence_info,
    )


def run_monte_carlo_with_correlation(
    function: Callable[..., float],
    input_distributions: dict[str, Distribution],
    correlation_matrix: Optional[np.ndarray] = None,
    n_samples: int = 10000,
    random_state: Optional[int] = None,
) -> MonteCarloResult:
    """Run Monte Carlo simulation with correlated inputs.

    Args:
        function: Function to evaluate
        input_distributions: Dictionary mapping parameter names to their distributions
        correlation_matrix: Correlation matrix between inputs (square matrix, size = len(input_distributions))
        n_samples: Number of Monte Carlo samples
        random_state: Random seed for reproducibility

    Returns:
        MonteCarloResult with output distribution statistics

    Note:
        Correlation handling is simplified. For full implementation, would use
        Cholesky decomposition or copula methods.
    """
    if correlation_matrix is None:
        # No correlation - use standard Monte Carlo
        return run_monte_carlo(function, input_distributions, n_samples, random_state)

    # For now, return standard Monte Carlo
    # Full correlation implementation would require more sophisticated sampling
    # This is a placeholder for future enhancement
    return run_monte_carlo(function, input_distributions, n_samples, random_state)
