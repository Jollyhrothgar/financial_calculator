# Financial Calculator User Guide

## Overview

The Financial Calculator is a comprehensive tool for modeling equity compensation scenarios and calculating tax implications for startup employees, with a focus on California tax considerations. It supports Incentive Stock Options (ISOs), Non-Qualified Stock Options (NSOs), and Restricted Stock Units (RSUs), with advanced features including:

- Federal and California tax calculations (2023-2030)
- Alternative Minimum Tax (AMT) modeling and crossover point analysis
- Qualified Small Business Stock (QSBS) eligibility and exclusion calculations
- Multi-year horizon planning
- Uncertainty modeling with Monte Carlo simulation
- Optimization algorithms for tax-efficient strategies

## Installation

### Prerequisites

- Python 3.13 or higher
- [UV](https://github.com/astral-sh/uv) package manager

### Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd financial_calculator
```

2. Install dependencies using UV:
```bash
uv sync
```

3. Verify installation:
```bash
uv run python -m financial_calculator --version
```

## Quick Start

### Command-Line Interface

The simplest way to use the calculator is through the command-line interface:

```bash
# Interactive mode (guided prompts)
uv run python -m financial_calculator calculate --interactive

# From command-line arguments
uv run python -m financial_calculator calculate \
  --equity-type ISO \
  --grant-date 2025-01-01 \
  --shares 10000 \
  --strike-price 0.50 \
  --exercise-date 2027-06-01 \
  --sale-date 2028-06-01 \
  --income 200000 \
  --filing-status Single
```

### Configuration File

For more complex scenarios, use a YAML configuration file:

```yaml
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
  exercise_date: 2027-06-01
  shares_to_exercise: 5000
  sale_date: 2028-06-01
  shares_to_sell: 5000
  fmv_at_exercise: 5.00
  fmv_at_sale: 10.00

personal:
  annual_income: 200000
  filing_status: Single
  deductions: 10000
```

Then run:
```bash
uv run python -m financial_calculator calculate --config scenario.yaml
```

## Basic Usage

### Single Scenario Calculation

Calculate tax implications for a single exercise/sale scenario:

```bash
uv run python -m financial_calculator calculate \
  --equity-type ISO \
  --grant-date 2025-01-01 \
  --shares 10000 \
  --strike-price 0.50 \
  --exercise-date 2027-06-01 \
  --sale-date 2028-06-01 \
  --fmv-exercise 5.00 \
  --fmv-sale 10.00 \
  --income 200000 \
  --filing-status Single
```

### Multiple FMV Scenarios

Compare multiple future fair market value scenarios:

```bash
uv run python -m financial_calculator scenarios \
  --config base_scenario.yaml \
  --fmv-scenarios "2027-06-01:5.00,2027-06-01:7.50,2027-06-01:10.00"
```

### Optimization

Find optimal exercise/sale strategy:

```bash
uv run python -m financial_calculator optimize \
  --config base_scenario.yaml \
  --objective maximize_net_proceeds \
  --horizon 5
```

## Programmatic API

For advanced use cases, use the Python API directly:

```python
from financial_calculator.api import Calculator
from financial_calculator.scenarios.models import (
    Scenario, EquityGrant, VestingSchedule, ExerciseScenario, PersonalInfo
)
from datetime import date

# Create a scenario
scenario = Scenario(
    equity=EquityGrant(
        equity_type="ISO",
        grant_date=date(2025, 1, 1),
        shares_granted=10000,
        strike_price=0.50,
        fmv_at_grant=0.50,
    ),
    vesting=VestingSchedule(
        start_date=date(2025, 1, 1),
        period_years=4,
        cliff_years=1,
        frequency="monthly",
    ),
    exercise=ExerciseScenario(
        exercise_date=date(2027, 6, 1),
        shares_to_exercise=5000,
        sale_date=date(2028, 6, 1),
        shares_to_sell=5000,
        fmv_at_exercise=5.00,
        fmv_at_sale=10.00,
    ),
    personal=PersonalInfo(
        annual_income=200000.0,
        deductions=10000.0,
        filing_status="Single",
    ),
)

# Calculate
calculator = Calculator()
result = calculator.calculate(scenario)

# Access results
print(f"Net Proceeds: ${result.net_proceeds:,.2f}")
print(f"Total Tax: ${result.total_tax_liability:,.2f}")
print(f"Federal AMT: ${result.federal_amt_due:,.2f}")
```

## Key Concepts

### Equity Types

**ISOs (Incentive Stock Options)**:
- No ordinary income at exercise (if qualifying disposition)
- AMT preference item = bargain element at exercise
- Qualifying disposition: hold 2+ years from grant AND 1+ year from exercise
- Disqualifying disposition: ordinary income = bargain element

**NSOs (Non-Qualified Stock Options)**:
- Ordinary income at exercise = bargain element
- No AMT preference items
- Capital gains on post-exercise appreciation

**RSUs (Restricted Stock Units)**:
- Ordinary income at vesting = FMV at vesting
- No AMT preference items
- Capital gains on post-vesting appreciation

### Tax Years

The calculator supports tax years 2023-2030:
- **2023**: Baseline tax brackets
- **2025**: OBBBA (One Big Beautiful Bill Act) brackets with updated rates
- **2026-2030**: Inflation-adjusted brackets (4% for lower brackets, 2.3% for higher)

### AMT (Alternative Minimum Tax)

Federal AMT:
- Exemption: $88,100 (single) / $137,000 (joint) for 2025+
- Phase-out threshold: $500,000 (single) / $1,000,000 (joint)
- Phase-out rate: 50% (OBBBA change from 25%)
- ISO exercise creates AMT preference items

California AMT:
- Flat 7% rate
- No credit carryforward
- Lower exemption amounts

### QSBS (Qualified Small Business Stock)

Federal QSBS Exclusion:
- 100% exclusion up to $10M or 10x basis (whichever is less)
- Requires 5+ year holding period
- C-Corporation, <$50M gross assets, acquired at issuance

California QSBS:
- **No exclusion** - California does not conform to federal QSBS
- State tax still applies even if federal exclusion applies
- Calculator will flag this gap with a warning

## Advanced Features

### Uncertainty Modeling

Model uncertainty in future valuations and income:

```python
from financial_calculator.uncertainty import NormalDistribution, run_monte_carlo

def calculate_net_proceeds(fmv_at_sale: float) -> float:
    # Simplified calculation
    return fmv_at_sale * 1000 - 5000

fmv_distribution = NormalDistribution(mean=10.0, std=2.0)
result = run_monte_carlo(
    calculate_net_proceeds,
    {"fmv_at_sale": fmv_distribution},
    n_samples=10000
)

print(f"Expected Net Proceeds: ${result.mean:,.2f}")
print(f"95% CI: ${result.percentiles[5.0]:,.2f} - ${result.percentiles[95.0]:,.2f}")
print(f"VaR (5%): ${result.var_5:,.2f}")
```

### Multi-Year Planning

Model equity refreshes and cumulative tax burden:

```python
from financial_calculator.scenarios.horizon_calculator import (
    calculate_multi_year_horizon,
    add_equity_refresh,
)
from financial_calculator.scenarios.multi_year import (
    MultiYearHorizon,
    create_grant_timeline,
    add_exercise_event,
    add_sale_event,
)

# Create initial grant timeline
grant = EquityGrant(...)
vesting = VestingSchedule(...)
timeline = create_grant_timeline("grant1", grant, vesting)

# Add exercise and sale events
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
```

### Optimization

Find optimal exercise/sale strategy:

```python
from financial_calculator.api.optimizer import Optimizer, OptimizationConstraints

constraints = OptimizationConstraints(
    max_liquidity_per_year=50000.0,
    min_shares_to_hold=1000,
)

optimizer = Optimizer(base_scenario, constraints, horizon_years=5)

# Maximize net proceeds
result = optimizer.maximize_net_proceeds(method="grid_search")
print(f"Optimal Net Proceeds: ${result.optimal_value:,.2f}")
print(f"Optimal Schedule: {result.optimal_schedule}")

# Minimize tax burden
result = optimizer.minimize_tax_burden(method="grid_search")
print(f"Minimum Tax: ${result.optimal_value:,.2f}")
```

## Output Formats

### Human-Readable (Default)

The CLI outputs formatted tables with:
- Transaction summary
- Tax breakdown (federal, California, total)
- AMT information and insights
- QSBS eligibility and exclusions
- Net proceeds and effective tax rates

### JSON

For programmatic use:

```bash
uv run python -m financial_calculator calculate --config scenario.yaml --format json
```

### CSV

For parameter sweeps:

```bash
uv run python -m financial_calculator sweep \
  --config base.yaml \
  --sweep fmv_at_sale:5.0:20.0:2.5 \
  --format csv \
  --output results.csv
```

## Common Scenarios

### Early Exercise with 83(b) Election

For new grants, early exercise with Section 83(b) election can:
- Start QSBS holding period early
- Lock in low basis for capital gains
- Potentially avoid AMT (if exercised at grant FMV)

```yaml
equity:
  type: ISO
  grant_date: 2025-01-01
  shares_granted: 10000
  strike_price: 0.50
  fmv_at_grant: 0.50

scenario:
  exercise_date: 2025-01-15  # Early exercise
  fmv_at_exercise: 0.50  # Same as grant FMV

qsbs:
  section_83b_election: true
  section_83b_election_date: 2025-01-15
```

### AMT Crossover Point Analysis

Find the maximum ISO spread you can exercise without triggering AMT:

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

### Conservative Vest Strategy

Exercise and hold for long-term capital gains:

```yaml
scenario:
  exercise_date: 2026-06-01
  sale_date: 2028-06-01  # 2+ years after exercise for LTCG
  fmv_at_exercise: 5.00
  fmv_at_sale: 15.00
```

## Limitations and Disclaimers

### Tax Advice Disclaimer

**This calculator is for educational and planning purposes only. It is not tax, legal, or financial advice. Always consult with a qualified tax professional before making decisions about equity compensation.**

### Known Limitations

1. **Tax Bracket Data**: 2025+ brackets use OBBBA projections. Official IRS/FTB data may differ when released.

2. **Simplified Assumptions**:
   - Standard deduction only (no itemized deductions beyond SALT)
   - No other income sources beyond specified annual income
   - No tax credits beyond basic calculations

3. **AMT Credit Carryforward**: Simplified calculation. Actual AMT credit rules are complex.

4. **QSBS Eligibility**: Basic checks only. Full eligibility requires legal review.

5. **State Taxes**: California only. Other states not supported.

6. **Uncertainty Modeling**: Monte Carlo uses simplified correlation assumptions.

## Getting Help

### Command Help

```bash
uv run python -m financial_calculator --help
uv run python -m financial_calculator calculate --help
uv run python -m financial_calculator scenarios --help
uv run python -m financial_calculator optimize --help
```

### Examples

See the `examples/` directory for sample configuration files and use cases.

### Reporting Issues

Please report bugs or request features through the project's issue tracker.

## Next Steps

1. **Start Simple**: Run a basic calculation with your equity grant details
2. **Explore Scenarios**: Try different FMV values and exercise dates
3. **Check AMT**: Use the AMT crossover calculator to understand your limits
4. **Plan Multi-Year**: Model equity refreshes and cumulative taxes
5. **Optimize**: Use the optimizer to find tax-efficient strategies

Remember: This tool helps with planning, but always consult a tax professional for actual tax decisions.


