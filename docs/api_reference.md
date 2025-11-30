# API Reference

This document provides detailed API documentation for programmatic use of the Financial Calculator.

## Table of Contents

- [Calculator API](#calculator-api)
- [Scenario Models](#scenario-models)
- [Tax Calculations](#tax-calculations)
- [Equity Calculations](#equity-calculations)
- [Optimization](#optimization)
- [Uncertainty Modeling](#uncertainty-modeling)
- [Multi-Year Planning](#multi-year-planning)

## Calculator API

### `Calculator` Class

Main entry point for programmatic calculations.

```python
from financial_calculator.api import Calculator
from financial_calculator.scenarios.models import Scenario

calculator = Calculator()
result = calculator.calculate(scenario)
```

#### Methods

##### `calculate(scenario: Scenario, **kwargs) -> EquityCalculationResult`

Calculate tax implications for a single scenario.

**Parameters:**
- `scenario` (Scenario): Scenario with equity grant, vesting, exercise, and personal info
- `is_c_corp` (bool, optional): Whether company is C-Corporation (for QSBS)
- `gross_assets_under_50m` (bool, optional): Whether gross assets < $50M (for QSBS)
- `acquired_at_issuance` (bool, optional): Whether acquired at issuance (for QSBS)
- `section_83b_election` (bool, optional): Whether 83(b) election was made
- `section_83b_election_date` (date, optional): Date of 83(b) election
- `disposition_type` (str, optional): "qualifying" or "disqualifying" (for ISOs)

**Returns:**
- `EquityCalculationResult`: Complete tax calculation results

##### `calculate_with_uncertainty(scenario: Scenario, n_samples: int = 10000, **kwargs) -> UncertainValue`

Calculate with uncertainty modeling.

**Parameters:**
- `scenario` (Scenario): Base scenario
- `n_samples` (int): Number of Monte Carlo samples
- Additional kwargs as in `calculate()`

**Returns:**
- `UncertainValue`: Results with uncertainty statistics

## Scenario Models

### `Scenario`

Main scenario data model.

```python
from financial_calculator.scenarios.models import Scenario

scenario = Scenario(
    equity=EquityGrant(...),
    vesting=VestingSchedule(...),
    exercise=ExerciseScenario(...),
    personal=PersonalInfo(...),
)
```

### `EquityGrant`

Equity grant information.

```python
EquityGrant(
    equity_type: Literal["ISO", "NSO", "RSU"],
    grant_date: date,
    shares_granted: int,
    strike_price: float,  # 0.0 for RSUs
    fmv_at_grant: float,
)
```

### `VestingSchedule`

Vesting schedule configuration.

```python
VestingSchedule(
    start_date: date,
    period_years: float,
    cliff_years: float,
    frequency: Literal["monthly", "quarterly", "annual"],
)
```

### `ExerciseScenario`

Exercise and sale scenario.

```python
ExerciseScenario(
    exercise_date: date,
    shares_to_exercise: int,
    sale_date: date,
    shares_to_sell: int,
    fmv_at_exercise: float,
    fmv_at_sale: float,
)
```

### `PersonalInfo`

Personal financial information.

```python
PersonalInfo(
    annual_income: float,
    filing_status: Literal["Single", "MarriedFilingJointly", "HeadOfHousehold"],
    deductions: float,
    salt_deduction: float = 0.0,
    state: str = "CA",
)
```

## Tax Calculations

### Federal Tax

```python
from financial_calculator.tax.federal import (
    calculate_ordinary_income_tax,
    calculate_capital_gains_tax,
)

tax = calculate_ordinary_income_tax(
    taxable_income=200000.0,
    filing_status="Single",
    tax_year=2025,
)

cg_tax = calculate_capital_gains_tax(
    taxable_capital_gain=50000.0,
    ordinary_income=200000.0,
    filing_status="Single",
    tax_year=2025,
    is_long_term=True,
)
```

### California Tax

```python
from financial_calculator.tax.california import (
    calculate_ordinary_income_tax,
    calculate_capital_gains_tax,
)

tax = calculate_ordinary_income_tax(
    taxable_income=200000.0,
    filing_status="Single",
    tax_year=2025,
)

# Note: California taxes capital gains as ordinary income
cg_tax = calculate_capital_gains_tax(
    taxable_capital_gain=50000.0,
    ordinary_income=200000.0,
    filing_status="Single",
    tax_year=2025,
)
```

### AMT Calculations

```python
from financial_calculator.tax.amt import (
    calculate_federal_amt,
    calculate_california_amt,
)

federal_amt = calculate_federal_amt(
    regular_taxable_income=200000.0,
    amt_preference_items=50000.0,
    filing_status="Single",
    tax_year=2025,
    standard_deduction_used=14600.0,
    salt_deduction_used=20000.0,
)

california_amt = calculate_california_amt(
    regular_taxable_income=200000.0,
    amt_preference_items=50000.0,
    filing_status="Single",
    tax_year=2025,
    standard_deduction_used=0.0,
    salt_deduction_used=0.0,
)
```

### AMT Crossover Point

```python
from financial_calculator.tax.amt_crossover import calculate_amt_crossover_point

result = calculate_amt_crossover_point(
    annual_income=200000.0,
    deductions_amount=10000.0,
    salt_paid=20000.0,
    filing_status="Single",
    tax_year=2025,
)

print(f"Max ISO Spread: ${result.max_iso_spread:,.2f}")
print(f"Effective Marginal Rate: {result.effective_marginal_rate:.1%}")
```

## Equity Calculations

### ISO Calculations

```python
from financial_calculator.equity.iso import ISOCalculator

calculator = ISOCalculator()
result = calculator.calculate_taxes(
    grant_date=date(2025, 1, 1),
    shares_granted=10000,
    strike_price=0.50,
    fmv_at_grant=0.50,
    vesting_start=date(2025, 1, 1),
    vesting_years=4,
    cliff_years=1,
    vesting_frequency="monthly",
    exercise_date=date(2027, 6, 1),
    shares_to_exercise=5000,
    sale_date=date(2028, 6, 1),
    shares_to_sell=5000,
    fmv_at_exercise=5.00,
    fmv_at_sale=10.00,
    annual_income=200000.0,
    deductions=10000.0,
    filing_status="Single",
    tax_year=2025,
    is_c_corp=True,
    gross_assets_under_50m=True,
    acquired_at_issuance=True,
    section_83b_election=True,
    section_83b_election_date=date(2025, 1, 15),
    disposition_type="qualifying",
)
```

### NSO Calculations

```python
from financial_calculator.equity.nso import NSOCalculator

calculator = NSOCalculator()
result = calculator.calculate_taxes(
    # ... same parameters as ISO ...
)
```

### RSU Calculations

```python
from financial_calculator.equity.rsu import RSUCalculator

calculator = RSUCalculator()
result = calculator.calculate_taxes(
    # ... same parameters, but strike_price should be 0.0 ...
    strike_price=0.0,
)
```

## Optimization

### `Optimizer` Class

```python
from financial_calculator.api.optimizer import Optimizer, OptimizationConstraints

constraints = OptimizationConstraints(
    max_liquidity_per_year=50000.0,
    max_total_liquidity=200000.0,
    min_shares_to_hold=1000,
    max_shares_to_exercise_per_year=10000,
    exercise_dates=[date(2027, 6, 1), date(2028, 6, 1)],
    risk_tolerance="moderate",
)

optimizer = Optimizer(base_scenario, constraints, horizon_years=5)

# Maximize net proceeds
result = optimizer.maximize_net_proceeds(
    fmv_scenarios=None,
    method="grid_search",
)

# Minimize tax burden
result = optimizer.minimize_tax_burden(
    fmv_scenarios=None,
    method="grid_search",
)
```

### `OptimizationResult`

```python
@dataclass
class OptimizationResult:
    optimal_schedule: list[dict]  # List of exercise/sale events
    optimal_value: float  # Optimal objective value
    objective_name: str  # "maximize_net_proceeds" or "minimize_tax_burden"
    iterations: int  # Number of iterations
    convergence_info: dict  # Convergence details
    all_candidates: list[dict] | None  # All evaluated candidates
```

## Uncertainty Modeling

### Distributions

```python
from financial_calculator.uncertainty.distributions import (
    NormalDistribution,
    LogNormalDistribution,
    UniformDistribution,
    TriangularDistribution,
    RangeDistribution,
    CustomDistribution,
)

# Normal distribution
dist = NormalDistribution(mean=100.0, std=10.0)
samples = dist.sample(1000)

# Log-normal distribution (for positive values)
dist = LogNormalDistribution(mean=2.0, std=0.5)
samples = dist.sample(1000)

# Uniform distribution
dist = UniformDistribution(min_val=0.0, max_val=100.0)
samples = dist.sample(1000)

# Triangular distribution
dist = TriangularDistribution(min_val=0.0, most_likely=50.0, max_val=100.0)
samples = dist.sample(1000)

# Range distribution (alias for triangular)
dist = RangeDistribution(min_val=0.0, max_val=100.0, most_likely=50.0)
samples = dist.sample(1000)

# Custom distribution
def sample_fn(n: int) -> np.ndarray:
    return np.random.choice([10.0, 20.0, 30.0], n)

dist = CustomDistribution(sample_fn=sample_fn, mean=20.0, std=10.0)
samples = dist.sample(1000)
```

### Monte Carlo Simulation

```python
from financial_calculator.uncertainty.monte_carlo import run_monte_carlo

def calculate_net_proceeds(fmv_at_sale: float, shares: float) -> float:
    return fmv_at_sale * shares - 5000

fmv_dist = NormalDistribution(mean=10.0, std=2.0)
shares_dist = UniformDistribution(min_val=1000.0, max_val=5000.0)

result = run_monte_carlo(
    calculate_net_proceeds,
    {"fmv_at_sale": fmv_dist, "shares": shares_dist},
    n_samples=10000,
    random_state=42,
)

print(f"Mean: ${result.mean:,.2f}")
print(f"Std: ${result.std:,.2f}")
print(f"VaR (5%): ${result.var_5:,.2f}")
print(f"CVaR (5%): ${result.cvar_5:,.2f}")
```

### Risk Metrics

```python
from financial_calculator.uncertainty.risk_metrics import (
    calculate_var,
    calculate_cvar,
    calculate_sharpe_ratio,
    calculate_statistics,
)

samples = np.array([...])

# Value at Risk
var_5 = calculate_var(samples, confidence_level=0.05)

# Conditional VaR
cvar_5 = calculate_cvar(samples, confidence_level=0.05)

# Sharpe ratio
returns = np.array([0.1, 0.15, 0.12, 0.08, 0.10])
sharpe = calculate_sharpe_ratio(returns, risk_free_rate=0.02)

# Comprehensive statistics
stats = calculate_statistics(samples)
# Returns: {"mean", "std", "min", "max", "median", "percentiles", "var_5", "cvar_5"}
```

### UncertainValue

```python
from financial_calculator.uncertainty.wrapper import UncertainValue

# From point estimate
value = UncertainValue.from_point_estimate(1000.0)

# From Monte Carlo result
value = UncertainValue.from_monte_carlo_result(mc_result)

# Get confidence interval
ci = value.ci_95()  # Returns (lower, upper)
```

## Multi-Year Planning

### Creating a Horizon

```python
from financial_calculator.scenarios.horizon_calculator import (
    calculate_multi_year_horizon,
    add_equity_refresh,
    get_horizon_summary,
)
from financial_calculator.scenarios.multi_year import (
    MultiYearHorizon,
    create_grant_timeline,
    add_exercise_event,
    add_sale_event,
)

# Create grant timeline
timeline = create_grant_timeline("grant1", grant, vesting)

# Add events
add_exercise_event(timeline, date(2026, 6, 1), 5000, 5.00)
add_sale_event(timeline, date(2027, 6, 1), 5000, 10.00)

# Create horizon
horizon = MultiYearHorizon(
    start_year=2025,
    end_year=2030,
    personal_info=PersonalInfo(...),
)
horizon.grants.append(timeline)

# Add equity refresh
add_equity_refresh(horizon, "grant2", grant2, vesting2)

# Calculate
result = calculate_multi_year_horizon(horizon)

# Get summary
summary = get_horizon_summary(result)
```

## QSBS Calculations

### Eligibility Check

```python
from financial_calculator.equity.qsbs import check_qsbs_eligibility

eligibility = check_qsbs_eligibility(
    grant_date=date(2025, 1, 1),
    exercise_date=date(2025, 1, 15),
    sale_date=date(2030, 1, 15),
    is_c_corp=True,
    gross_assets_under_50m=True,
    acquired_at_issuance=True,
    section_83b_election=True,
    section_83b_election_date=date(2025, 1, 15),
)

if eligibility.eligible:
    print("QSBS eligible!")
else:
    print(f"Issues: {eligibility.issues}")
```

### Exclusion Calculation

```python
from financial_calculator.equity.qsbs import calculate_qsbs_exclusion

result = calculate_qsbs_exclusion(
    capital_gain=1000000.0,
    basis=100000.0,
    eligibility=eligibility,
)

print(f"Federal Exclusion: ${result.federal_exclusion_amount:,.2f}")
print(f"California Taxable Gain: ${result.california_taxable_gain:,.2f}")
if result.california_gap_warning:
    print("⚠️  California does not conform to federal QSBS exclusion")
```

## Error Handling

Most functions raise `ValueError` for invalid inputs:

```python
try:
    result = calculate_scenario(scenario)
except ValueError as e:
    print(f"Error: {e}")
```

Common errors:
- Invalid dates (e.g., exercise before grant)
- No vested shares at exercise date
- Invalid tax year (not 2023-2030)
- Invalid filing status or equity type

## Type Hints

All functions use Python type hints for better IDE support and documentation:

```python
from datetime import date
from typing import Literal

def calculate_tax(
    income: float,
    filing_status: Literal["Single", "MarriedFilingJointly", "HeadOfHousehold"],
    tax_year: int,
) -> float:
    ...
```

## Performance Considerations

- **Monte Carlo**: Default 10,000 samples. Increase for higher accuracy, decrease for speed.
- **Optimization**: Grid search can be slow for large parameter spaces. Consider limiting date ranges.
- **Multi-Year**: Calculations are sequential. Large horizons may take time.

## Best Practices

1. **Validate Inputs**: Use `validate_scenario_dates()` and other validation functions
2. **Handle Errors**: Wrap calculations in try/except blocks
3. **Use Type Hints**: Leverage IDE autocomplete and type checking
4. **Cache Results**: For repeated calculations, cache tax bracket lookups
5. **Uncertainty**: Start with point estimates, add uncertainty as needed


