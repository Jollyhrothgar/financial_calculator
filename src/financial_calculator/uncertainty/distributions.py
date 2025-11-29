"""Probability distributions for uncertainty modeling."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Callable, Optional

import numpy as np


@dataclass
class DistributionResult:
    """Result of sampling from a distribution."""

    samples: np.ndarray
    """Array of sampled values."""

    mean: float
    """Mean of the distribution."""

    std: float
    """Standard deviation of the distribution."""

    median: float
    """Median of the distribution."""

    percentiles: dict[float, float]
    """Dictionary mapping percentile (0-100) to value."""


class Distribution(ABC):
    """Base class for probability distributions."""

    @abstractmethod
    def sample(self, n: int, random_state: Optional[int] = None) -> np.ndarray:
        """Sample n values from the distribution.

        Args:
            n: Number of samples to generate
            random_state: Random seed for reproducibility

        Returns:
            Array of sampled values
        """
        pass

    @abstractmethod
    def mean(self) -> float:
        """Calculate the mean of the distribution.

        Returns:
            Mean value
        """
        pass

    @abstractmethod
    def std(self) -> float:
        """Calculate the standard deviation of the distribution.

        Returns:
            Standard deviation
        """
        pass

    def sample_with_stats(self, n: int, random_state: Optional[int] = None) -> DistributionResult:
        """Sample from distribution and calculate statistics.

        Args:
            n: Number of samples to generate
            random_state: Random seed for reproducibility

        Returns:
            DistributionResult with samples and statistics
        """
        samples = self.sample(n, random_state)

        percentiles = {
            5.0: float(np.percentile(samples, 5)),
            25.0: float(np.percentile(samples, 25)),
            50.0: float(np.percentile(samples, 50)),
            75.0: float(np.percentile(samples, 75)),
            95.0: float(np.percentile(samples, 95)),
        }

        return DistributionResult(
            samples=samples,
            mean=float(np.mean(samples)),
            std=float(np.std(samples)),
            median=float(np.median(samples)),
            percentiles=percentiles,
        )


class NormalDistribution(Distribution):
    """Normal (Gaussian) distribution."""

    def __init__(self, mean: float, std: float):
        """Initialize normal distribution.

        Args:
            mean: Mean of the distribution
            std: Standard deviation of the distribution
        """
        if std < 0:
            raise ValueError("Standard deviation must be non-negative")
        self._mean = mean
        self._std = std

    def sample(self, n: int, random_state: Optional[int] = None) -> np.ndarray:
        """Sample from normal distribution."""
        rng = np.random.RandomState(random_state) if random_state else np.random
        return rng.normal(self._mean, self._std, n)

    def mean(self) -> float:
        """Return mean of normal distribution."""
        return self._mean

    def std(self) -> float:
        """Return standard deviation of normal distribution."""
        return self._std


class LogNormalDistribution(Distribution):
    """Log-normal distribution (for positive values with multiplicative uncertainty)."""

    def __init__(self, mean: float, std: float):
        """Initialize log-normal distribution.

        Args:
            mean: Mean of the underlying normal distribution (in log space)
            std: Standard deviation of the underlying normal distribution (in log space)
        """
        if std < 0:
            raise ValueError("Standard deviation must be non-negative")
        self._mean = mean
        self._std = std

    def sample(self, n: int, random_state: Optional[int] = None) -> np.ndarray:
        """Sample from log-normal distribution."""
        rng = np.random.RandomState(random_state) if random_state else np.random
        return rng.lognormal(self._mean, self._std, n)

    def mean(self) -> float:
        """Return mean of log-normal distribution."""
        return float(np.exp(self._mean + (self._std**2) / 2))

    def std(self) -> float:
        """Return standard deviation of log-normal distribution."""
        variance = (np.exp(self._std**2) - 1) * np.exp(2 * self._mean + self._std**2)
        return float(np.sqrt(variance))


class UniformDistribution(Distribution):
    """Uniform distribution over a range."""

    def __init__(self, min_val: float, max_val: float):
        """Initialize uniform distribution.

        Args:
            min_val: Minimum value
            max_val: Maximum value
        """
        if min_val >= max_val:
            raise ValueError("min_val must be less than max_val")
        self._min = min_val
        self._max = max_val

    def sample(self, n: int, random_state: Optional[int] = None) -> np.ndarray:
        """Sample from uniform distribution."""
        rng = np.random.RandomState(random_state) if random_state else np.random
        return rng.uniform(self._min, self._max, n)

    def mean(self) -> float:
        """Return mean of uniform distribution."""
        return (self._min + self._max) / 2.0

    def std(self) -> float:
        """Return standard deviation of uniform distribution."""
        return float(np.sqrt(((self._max - self._min) ** 2) / 12.0))


class TriangularDistribution(Distribution):
    """Triangular distribution (min, most_likely, max)."""

    def __init__(self, min_val: float, most_likely: float, max_val: float):
        """Initialize triangular distribution.

        Args:
            min_val: Minimum value
            most_likely: Most likely value (mode)
            max_val: Maximum value
        """
        if not (min_val <= most_likely <= max_val):
            raise ValueError("Values must satisfy: min <= most_likely <= max")
        self._min = min_val
        self._most_likely = most_likely
        self._max = max_val

    def sample(self, n: int, random_state: Optional[int] = None) -> np.ndarray:
        """Sample from triangular distribution."""
        rng = np.random.RandomState(random_state) if random_state else np.random
        # Use numpy's triangular distribution
        return rng.triangular(self._min, self._most_likely, self._max, n)

    def mean(self) -> float:
        """Return mean of triangular distribution."""
        return (self._min + self._most_likely + self._max) / 3.0

    def std(self) -> float:
        """Return standard deviation of triangular distribution."""
        variance = (
            (self._min**2 + self._most_likely**2 + self._max**2)
            - (self._min * self._most_likely)
            - (self._min * self._max)
            - (self._most_likely * self._max)
        ) / 18.0
        return float(np.sqrt(variance))


class RangeDistribution(Distribution):
    """Range distribution (min, max, most_likely) - alias for Triangular."""

    def __init__(self, min_val: float, max_val: float, most_likely: float):
        """Initialize range distribution.

        Args:
            min_val: Minimum value
            max_val: Maximum value
            most_likely: Most likely value
        """
        self._triangular = TriangularDistribution(min_val, most_likely, max_val)

    def sample(self, n: int, random_state: Optional[int] = None) -> np.ndarray:
        """Sample from range distribution."""
        return self._triangular.sample(n, random_state)

    def mean(self) -> float:
        """Return mean of range distribution."""
        return self._triangular.mean()

    def std(self) -> float:
        """Return standard deviation of range distribution."""
        return self._triangular.std()


class CustomDistribution(Distribution):
    """Custom distribution defined by a sampling function."""

    def __init__(self, sample_fn: Callable[[int], np.ndarray], mean: float, std: float):
        """Initialize custom distribution.

        Args:
            sample_fn: Function that takes n and returns n samples
            mean: Expected mean of the distribution
            std: Expected standard deviation of the distribution
        """
        self._sample_fn = sample_fn
        self._mean = mean
        self._std = std

    def sample(self, n: int, random_state: Optional[int] = None) -> np.ndarray:
        """Sample from custom distribution."""
        # Note: random_state may not be used by custom function
        return self._sample_fn(n)

    def mean(self) -> float:
        """Return expected mean of custom distribution."""
        return self._mean

    def std(self) -> float:
        """Return expected standard deviation of custom distribution."""
        return self._std
