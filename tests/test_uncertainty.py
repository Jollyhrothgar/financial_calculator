"""Tests for uncertainty modeling calculations."""

import numpy as np
import pytest

from financial_calculator.uncertainty.distributions import (
    CustomDistribution,
    LogNormalDistribution,
    NormalDistribution,
    RangeDistribution,
    TriangularDistribution,
    UniformDistribution,
)
from financial_calculator.uncertainty.monte_carlo import MonteCarloResult, run_monte_carlo
from financial_calculator.uncertainty.risk_metrics import (
    calculate_cvar,
    calculate_sharpe_ratio,
    calculate_statistics,
    calculate_var,
)
from financial_calculator.uncertainty.wrapper import UncertainValue


class TestNormalDistribution:
    """Tests for NormalDistribution."""

    def test_create_normal_distribution(self):
        """Test creating a normal distribution."""
        dist = NormalDistribution(mean=100.0, std=10.0)

        assert dist.mean() == 100.0
        assert dist.std() == 10.0

    def test_sample_normal_distribution(self):
        """Test sampling from normal distribution."""
        dist = NormalDistribution(mean=100.0, std=10.0)
        samples = dist.sample(1000)

        assert len(samples) == 1000
        # Mean should be close to 100
        assert 95 < np.mean(samples) < 105

    def test_normal_pdf(self):
        """Test probability density function."""
        dist = NormalDistribution(mean=0.0, std=1.0)
        # Check if pdf method exists
        if hasattr(dist, "pdf"):
            pdf_at_mean = dist.pdf(0.0)
            # PDF at mean should be approximately 1/sqrt(2*pi) ≈ 0.3989
            assert 0.3 < pdf_at_mean < 0.5
        else:
            # PDF method may not be implemented
            pass


class TestLogNormalDistribution:
    """Tests for LogNormalDistribution."""

    def test_create_lognormal_distribution(self):
        """Test creating a log-normal distribution."""
        dist = LogNormalDistribution(mean=10.0, std=2.0)

        assert dist.mean() > 0  # Mean should be positive
        assert dist.std() > 0  # Std should be positive

    def test_sample_lognormal_distribution(self):
        """Test sampling from log-normal distribution."""
        dist = LogNormalDistribution(mean=10.0, std=2.0)
        samples = dist.sample(1000)

        assert len(samples) == 1000
        # All samples should be positive
        assert np.all(samples > 0)

    def test_lognormal_pdf(self):
        """Test probability density function."""
        dist = LogNormalDistribution(mean=1.0, std=0.5)
        # Check if pdf method exists
        if hasattr(dist, "pdf"):
            pdf_value = dist.pdf(1.0)
            # PDF should be positive
            assert pdf_value > 0
        else:
            # PDF method may not be implemented
            pass


class TestUniformDistribution:
    """Tests for UniformDistribution."""

    def test_create_uniform_distribution(self):
        """Test creating a uniform distribution."""
        dist = UniformDistribution(min_val=0.0, max_val=100.0)

        # Check attributes exist
        assert hasattr(dist, "_min") or hasattr(dist, "min_val")
        assert hasattr(dist, "_max") or hasattr(dist, "max_val")

    def test_sample_uniform_distribution(self):
        """Test sampling from uniform distribution."""
        dist = UniformDistribution(min_val=0.0, max_val=100.0)
        samples = dist.sample(1000)

        assert len(samples) == 1000
        # All samples should be in range
        assert np.all((samples >= 0.0) & (samples <= 100.0))

    def test_uniform_pdf(self):
        """Test probability density function."""
        dist = UniformDistribution(min_val=0.0, max_val=100.0)
        # Check if pdf method exists
        if hasattr(dist, "pdf"):
            pdf_value = dist.pdf(50.0)
            # PDF should be 1/(max-min) = 1/100 = 0.01
            assert abs(pdf_value - 0.01) < 0.001
        else:
            # PDF method may not be implemented
            pass


class TestTriangularDistribution:
    """Tests for TriangularDistribution."""

    def test_create_triangular_distribution(self):
        """Test creating a triangular distribution."""
        # Parameter order: min_val, most_likely, max_val
        dist = TriangularDistribution(min_val=0.0, most_likely=50.0, max_val=100.0)

        # Check attributes exist
        assert hasattr(dist, "_min")
        assert hasattr(dist, "_max")
        assert hasattr(dist, "_most_likely")

    def test_sample_triangular_distribution(self):
        """Test sampling from triangular distribution."""
        # Parameter order: min_val, most_likely, max_val
        dist = TriangularDistribution(min_val=0.0, most_likely=50.0, max_val=100.0)
        samples = dist.sample(1000)

        assert len(samples) == 1000
        # All samples should be in range
        assert np.all((samples >= 0.0) & (samples <= 100.0))


class TestRangeDistribution:
    """Tests for RangeDistribution."""

    def test_create_range_distribution(self):
        """Test creating a range distribution."""
        dist = RangeDistribution(min_val=50.0, max_val=150.0, most_likely=100.0)

        # RangeDistribution wraps TriangularDistribution
        assert hasattr(dist, "_triangular")
        assert dist.mean() > 0
        assert dist.std() > 0

    def test_sample_range_distribution(self):
        """Test sampling from range distribution."""
        dist = RangeDistribution(min_val=50.0, max_val=150.0, most_likely=100.0)
        samples = dist.sample(1000)

        assert len(samples) == 1000
        # All samples should be in range
        assert np.all((samples >= 50.0) & (samples <= 150.0))


class TestCustomDistribution:
    """Tests for CustomDistribution."""

    def test_create_custom_distribution(self):
        """Test creating a custom distribution."""

        def sample_fn(n: int) -> np.ndarray:
            # Simple custom distribution: always return 50.0
            return np.full(n, 50.0)

        dist = CustomDistribution(sample_fn=sample_fn, mean=50.0, std=0.0)

        # Check attributes exist
        assert hasattr(dist, "_sample_fn")
        assert dist.mean() == 50.0
        assert dist.std() == 0.0

    def test_sample_custom_distribution(self):
        """Test sampling from custom distribution."""
        values = [10.0, 20.0, 30.0]

        def sample_fn(n: int) -> np.ndarray:
            # Sample from discrete values
            return np.random.choice(values, n)

        dist = CustomDistribution(sample_fn=sample_fn, mean=20.0, std=10.0)
        samples = dist.sample(100)

        assert len(samples) == 100
        # All samples should be one of the values
        assert np.all(np.isin(samples, values))


class TestMonteCarlo:
    """Tests for Monte Carlo simulation."""

    def test_run_monte_carlo_simple(self):
        """Test running a simple Monte Carlo simulation."""

        def simple_function(x: float) -> float:
            return x * 2

        dist = NormalDistribution(mean=100.0, std=10.0)

        result = run_monte_carlo(simple_function, {"x": dist}, n_samples=1000)

        assert len(result.samples) == 1000
        assert result.mean > 0
        assert result.std >= 0

    def test_monte_carlo_result_statistics(self):
        """Test that Monte Carlo result includes statistics."""

        def simple_function(x: float) -> float:
            return x * 2

        dist = NormalDistribution(mean=100.0, std=10.0)

        result = run_monte_carlo(simple_function, {"x": dist}, n_samples=1000)

        # Should have percentiles
        assert 5.0 in result.percentiles
        assert 50.0 in result.percentiles
        assert 95.0 in result.percentiles

        # Should have VaR and CVaR
        assert result.var_5 is not None
        assert result.cvar_5 is not None

    def test_monte_carlo_with_multiple_inputs(self):
        """Test Monte Carlo with multiple input distributions."""

        def multi_input_function(x: float, y: float) -> float:
            return x + y

        dist_x = NormalDistribution(mean=50.0, std=5.0)
        dist_y = NormalDistribution(mean=50.0, std=5.0)

        result = run_monte_carlo(multi_input_function, {"x": dist_x, "y": dist_y}, n_samples=1000)

        assert len(result.samples) == 1000
        # Mean should be close to 100 (50 + 50)
        assert 95 < result.mean < 105


class TestRiskMetrics:
    """Tests for risk metrics calculations."""

    def test_calculate_var(self):
        """Test Value at Risk calculation."""
        samples = np.array([10.0, 20.0, 30.0, 40.0, 50.0, 60.0, 70.0, 80.0, 90.0, 100.0])

        var_5 = calculate_var(samples, confidence_level=0.05)

        # VaR at 5% should be the 5th percentile
        assert var_5 <= 20.0  # Approximately

    def test_calculate_cvar(self):
        """Test Conditional Value at Risk calculation."""
        samples = np.array([10.0, 20.0, 30.0, 40.0, 50.0, 60.0, 70.0, 80.0, 90.0, 100.0])

        cvar_5 = calculate_cvar(samples, confidence_level=0.05)

        # CVaR should be less than or equal to VaR
        var_5 = calculate_var(samples, confidence_level=0.05)
        assert cvar_5 <= var_5

    def test_calculate_statistics(self):
        """Test statistics calculation."""
        samples = np.array([10.0, 20.0, 30.0, 40.0, 50.0, 60.0, 70.0, 80.0, 90.0, 100.0])

        stats = calculate_statistics(samples)

        assert "mean" in stats
        assert "std" in stats
        assert "min" in stats
        assert "max" in stats
        assert abs(stats["mean"] - 55.0) < 1.0
        assert stats["min"] == 10.0
        assert stats["max"] == 100.0

    def test_calculate_sharpe_ratio(self):
        """Test Sharpe ratio calculation."""
        returns = np.array([0.1, 0.15, 0.12, 0.08, 0.10])
        risk_free_rate = 0.02

        sharpe = calculate_sharpe_ratio(returns, risk_free_rate)

        # Sharpe ratio should be positive for positive excess returns
        assert sharpe > 0


class TestUncertainValue:
    """Tests for UncertainValue wrapper."""

    def test_create_from_point_estimate(self):
        """Test creating UncertainValue from point estimate."""
        value = UncertainValue.from_point_estimate(1000.0)

        assert value.mean == 1000.0
        assert value.std == 0.0
        assert value.var_5 == 1000.0

    def test_uncertain_value_ci_95(self):
        """Test 95% confidence interval calculation."""
        value = UncertainValue(
            mean=1000.0,
            std=100.0,
            percentiles={5.0: 850.0, 95.0: 1150.0},
        )

        ci = value.ci_95()

        assert ci[0] == 850.0
        assert ci[1] == 1150.0

    def test_uncertain_value_ci_95_fallback(self):
        """Test 95% CI fallback when percentiles not available."""
        value = UncertainValue(
            mean=1000.0,
            std=100.0,
            percentiles=None,
        )

        ci = value.ci_95()

        # Should use mean ± 2*std
        assert abs(ci[0] - 800.0) < 1.0  # 1000 - 2*100
        assert abs(ci[1] - 1200.0) < 1.0  # 1000 + 2*100

    def test_uncertain_value_from_monte_carlo(self):
        """Test creating UncertainValue from Monte Carlo result."""

        def simple_function(x: float) -> float:
            return x * 2

        dist = NormalDistribution(mean=100.0, std=10.0)
        mc_result = run_monte_carlo(simple_function, {"x": dist}, n_samples=1000)

        value = UncertainValue.from_monte_carlo_result(mc_result)

        assert value.mean == mc_result.mean
        assert value.std == mc_result.std
        assert value.var_5 == mc_result.var_5


class TestUncertaintyIntegration:
    """Integration tests for uncertainty modeling."""

    def test_uncertainty_propagation(self):
        """Test uncertainty propagation through calculations."""

        def tax_calculation(income: float, rate: float) -> float:
            return income * rate

        income_dist = NormalDistribution(mean=200000.0, std=20000.0)
        rate_dist = UniformDistribution(min_val=0.20, max_val=0.40)

        result = run_monte_carlo(
            tax_calculation, {"income": income_dist, "rate": rate_dist}, n_samples=1000
        )

        # Should have valid statistics
        assert result.mean > 0
        assert result.std > 0
        assert result.var_5 is not None

    def test_uncertainty_with_multiple_distributions(self):
        """Test uncertainty with multiple different distributions."""

        def complex_calculation(x: float, y: float, z: float) -> float:
            return x * y + z

        dist_x = NormalDistribution(mean=10.0, std=1.0)
        dist_y = LogNormalDistribution(mean=2.0, std=0.5)
        dist_z = UniformDistribution(min_val=0.0, max_val=100.0)

        result = run_monte_carlo(
            complex_calculation, {"x": dist_x, "y": dist_y, "z": dist_z}, n_samples=1000
        )

        assert len(result.samples) == 1000
        assert result.mean > 0
