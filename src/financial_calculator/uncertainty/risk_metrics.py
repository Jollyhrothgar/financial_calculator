"""Risk metrics calculations (VaR, CVaR, Sharpe ratio, etc.)."""

from typing import Optional

import numpy as np


def calculate_var(values: np.ndarray, confidence_level: float = 0.05) -> float:
    """Calculate Value at Risk (VaR).

    VaR is the value at the specified percentile (e.g., 5th percentile for 95% confidence).
    It represents the worst-case value that would occur with the given confidence level.

    Args:
        values: Array of values (e.g., net proceeds, returns)
        confidence_level: Confidence level (0.05 for 5th percentile, 0.01 for 1st percentile)

    Returns:
        VaR value (the value at the specified percentile)
    """
    if len(values) == 0:
        raise ValueError("Cannot calculate VaR on empty array")

    percentile = confidence_level * 100
    return float(np.percentile(values, percentile))


def calculate_cvar(values: np.ndarray, confidence_level: float = 0.05) -> float:
    """Calculate Conditional Value at Risk (CVaR) / Expected Shortfall.

    CVaR is the expected value of losses beyond the VaR threshold.
    It represents the average of the worst outcomes beyond the VaR.

    Args:
        values: Array of values (e.g., net proceeds, returns)
        confidence_level: Confidence level (0.05 for 5th percentile)

    Returns:
        CVaR value (expected value in the tail beyond VaR)
    """
    if len(values) == 0:
        raise ValueError("Cannot calculate CVaR on empty array")

    var = calculate_var(values, confidence_level)
    # Calculate mean of values below VaR
    tail_values = values[values <= var]

    if len(tail_values) == 0:
        return var

    return float(np.mean(tail_values))


def calculate_sharpe_ratio(returns: np.ndarray, risk_free_rate: float = 0.0) -> float:
    """Calculate Sharpe ratio (risk-adjusted return).

    Sharpe ratio = (Mean Return - Risk-Free Rate) / Standard Deviation of Returns

    Args:
        returns: Array of returns (e.g., percentage returns, not absolute values)
        risk_free_rate: Risk-free rate (default 0.0)

    Returns:
        Sharpe ratio
    """
    if len(returns) == 0:
        raise ValueError("Cannot calculate Sharpe ratio on empty array")

    mean_return = np.mean(returns)
    std_return = np.std(returns)

    if std_return == 0:
        return 0.0

    return float((mean_return - risk_free_rate) / std_return)


def calculate_statistics(values: np.ndarray) -> dict[str, float]:
    """Calculate comprehensive statistics for a distribution of values.

    Args:
        values: Array of values

    Returns:
        Dictionary with statistics: mean, std, min, max, median, percentiles, VaR, CVaR
    """
    if len(values) == 0:
        raise ValueError("Cannot calculate statistics on empty array")

    percentiles = {
        5.0: float(np.percentile(values, 5)),
        25.0: float(np.percentile(values, 25)),
        50.0: float(np.percentile(values, 50)),
        75.0: float(np.percentile(values, 75)),
        95.0: float(np.percentile(values, 95)),
    }

    return {
        "mean": float(np.mean(values)),
        "std": float(np.std(values)),
        "min": float(np.min(values)),
        "max": float(np.max(values)),
        "median": float(np.median(values)),
        "percentiles": percentiles,
        "var_5": calculate_var(values, 0.05),
        "cvar_5": calculate_cvar(values, 0.05),
    }
