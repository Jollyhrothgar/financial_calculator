"""Tests for sensitivity analysis."""

import numpy as np
import pytest

from financial_calculator.uncertainty.distributions import NormalDistribution, UniformDistribution
from financial_calculator.uncertainty.sensitivity import (
    SensitivityResult,
    one_at_a_time_sensitivity,
    sobol_sensitivity,
)


class TestOneAtATimeSensitivity:
    """Tests for one_at_a_time_sensitivity function."""

    def test_linear_function(self):
        """Test sensitivity analysis on a linear function."""
        def linear_func(x: float, y: float) -> float:
            return 2 * x + 3 * y

        base_values = {"x": 10.0, "y": 5.0}
        perturbations = {"x": 1.0, "y": 1.0}

        result = one_at_a_time_sensitivity(linear_func, base_values, perturbations)

        assert isinstance(result, SensitivityResult)
        assert "x" in result.sensitivity_indices
        assert "y" in result.sensitivity_indices
        # For linear function: sensitivity should match the coefficient
        assert abs(result.sensitivity_indices["x"] - 2.0) < 0.1
        assert abs(result.sensitivity_indices["y"] - 3.0) < 0.1

    def test_quadratic_function(self):
        """Test sensitivity analysis on a quadratic function."""
        def quadratic_func(x: float) -> float:
            return x ** 2

        base_values = {"x": 5.0}
        perturbations = {"x": 1.0}

        result = one_at_a_time_sensitivity(quadratic_func, base_values, perturbations)

        assert "x" in result.sensitivity_indices
        # Sensitivity should be higher for quadratic function
        assert result.sensitivity_indices["x"] > 0

    def test_ranking(self):
        """Test that parameters are ranked by sensitivity."""
        def func(a: float, b: float, c: float) -> float:
            return 10 * a + 5 * b + 1 * c

        base_values = {"a": 1.0, "b": 1.0, "c": 1.0}
        perturbations = {"a": 1.0, "b": 1.0, "c": 1.0}

        result = one_at_a_time_sensitivity(func, base_values, perturbations)

        # Check ranking: a should be most sensitive, then b, then c
        assert len(result.ranked_parameters) == 3
        assert result.ranked_parameters[0][0] == "a"  # Most sensitive
        assert result.ranked_parameters[1][0] == "b"
        assert result.ranked_parameters[2][0] == "c"  # Least sensitive

    def test_missing_parameter(self):
        """Test that missing parameters in perturbations are skipped."""
        def func(x: float, y: float) -> float:
            return x + y

        base_values = {"x": 1.0, "y": 1.0}
        perturbations = {"x": 1.0}  # y not in perturbations

        result = one_at_a_time_sensitivity(func, base_values, perturbations)

        assert "x" in result.sensitivity_indices
        assert "y" not in result.sensitivity_indices

    def test_zero_perturbation(self):
        """Test handling of zero perturbation."""
        def func(x: float) -> float:
            return x

        base_values = {"x": 1.0}
        perturbations = {"x": 0.0}

        result = one_at_a_time_sensitivity(func, base_values, perturbations)

        assert result.sensitivity_indices["x"] == 0.0


class TestSobolSensitivity:
    """Tests for sobol_sensitivity function."""

    def test_linear_function(self):
        """Test Sobol sensitivity on a linear function."""
        def linear_func(x: float, y: float) -> float:
            return 2 * x + 3 * y

        input_distributions = {
            "x": NormalDistribution(mean=10.0, std=1.0),
            "y": NormalDistribution(mean=5.0, std=1.0),
        }

        result = sobol_sensitivity(linear_func, input_distributions, n_samples=1000)

        assert isinstance(result, SensitivityResult)
        assert "x" in result.sensitivity_indices
        assert "y" in result.sensitivity_indices
        # Both should have positive sensitivity
        assert result.sensitivity_indices["x"] > 0
        assert result.sensitivity_indices["y"] > 0

    def test_single_parameter(self):
        """Test Sobol sensitivity with single parameter."""
        def func(x: float) -> float:
            return x ** 2

        input_distributions = {
            "x": UniformDistribution(min_val=0.0, max_val=10.0),
        }

        result = sobol_sensitivity(func, input_distributions, n_samples=500)

        assert "x" in result.sensitivity_indices
        assert result.sensitivity_indices["x"] > 0

    def test_ranking(self):
        """Test that parameters are ranked by sensitivity."""
        def func(a: float, b: float, c: float) -> float:
            return 10 * a + 5 * b + 1 * c

        input_distributions = {
            "a": NormalDistribution(mean=1.0, std=0.1),
            "b": NormalDistribution(mean=1.0, std=0.1),
            "c": NormalDistribution(mean=1.0, std=0.1),
        }

        result = sobol_sensitivity(func, input_distributions, n_samples=1000)

        # Check ranking: a should be most sensitive
        assert len(result.ranked_parameters) == 3
        # a should have highest sensitivity (coefficient 10)
        assert result.ranked_parameters[0][0] == "a"

    def test_all_samples_error(self):
        """Test that error is raised when all samples fail."""
        def failing_func(x: float) -> float:
            raise ValueError("Always fails")

        input_distributions = {
            "x": NormalDistribution(mean=1.0, std=0.1),
        }

        with pytest.raises(ValueError, match="All samples resulted in errors"):
            sobol_sensitivity(failing_func, input_distributions, n_samples=10)

    def test_random_state(self):
        """Test that random_state provides reproducibility."""
        def func(x: float, y: float) -> float:
            return x + y

        input_distributions = {
            "x": NormalDistribution(mean=1.0, std=0.1),
            "y": NormalDistribution(mean=1.0, std=0.1),
        }

        result1 = sobol_sensitivity(func, input_distributions, n_samples=100, random_state=42)
        result2 = sobol_sensitivity(func, input_distributions, n_samples=100, random_state=42)

        # Results should be identical with same random state
        assert result1.sensitivity_indices == result2.sensitivity_indices

    def test_nan_handling(self):
        """Test that NaN values are handled correctly."""
        def func_with_nan(x: float) -> float:
            if x < 0:
                return np.nan
            return x

        input_distributions = {
            "x": NormalDistribution(mean=5.0, std=2.0),  # Some values will be negative
        }

        result = sobol_sensitivity(func_with_nan, input_distributions, n_samples=1000)

        # Should still produce valid results (filtering out NaN)
        assert "x" in result.sensitivity_indices
        assert not np.isnan(result.sensitivity_indices["x"])


class TestSensitivityResult:
    """Tests for SensitivityResult dataclass."""

    def test_sensitivity_result_structure(self):
        """Test that SensitivityResult has correct structure."""
        result = SensitivityResult(
            parameter_names=["x", "y"],
            sensitivity_indices={"x": 0.8, "y": 0.3},
            ranked_parameters=[("x", 0.8), ("y", 0.3)],
        )

        assert result.parameter_names == ["x", "y"]
        assert result.sensitivity_indices == {"x": 0.8, "y": 0.3}
        assert result.ranked_parameters == [("x", 0.8), ("y", 0.3)]

