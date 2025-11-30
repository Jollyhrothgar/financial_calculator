# Project Overview {#project-overview}

You are building an application to compute financial scenarios to enable personal financial planning. Core functions include:

- Modeling of annual income and equity refreshes (if any).
- Support various equity / option exercise scenarios and visualize financial horizons.
- Explore and identify optimal planning patterns based on constraints (e.g. maximize yield after 5 years, minimize lifetime tax burden etc).

## Coding Guidelines {#coding-guidelines}

- Use python 3.13.X for python and UV to manage python dependencies.
- Use DRY principals and modular self-documenting code.
- Use the PEP 8 style guide for python code.
- Always use type hints.
- Always use good practices when it comes to building modules, classes, functions.
- Always keep AGENTS.md up to date with the latest status and plans.

## Tech Debt Cleanup {#tech-debt-cleanup}

As phases are complete, delete duplicate information from AGENTS.md. As we implement phases and add files, scan the sections of @AGENTS.md and then replace code / inlined docs with references to files that contain the information.

## Project Map {#project-map}

This section has links to each file in project with a short blurb of what's responsibilities and functions are. Always keep a tree-view and list view up to date. The tree view shows us how the project is structured, and the list view shows us in more detail what each file is for.

### Project Structure {#project-map-structure}

```text
financial_calculator/
├── main.py                    # Entry point for CLI application
├── pyproject.toml            # Python project configuration and dependencies
├── uv.lock                   # Locked dependency versions
├── README.md                 # Project documentation
├── AGENTS.md                 # This file - project status and planning
├── RESEARCH.md               # Comprehensive tax research document (2025-2030)
├── Equity_Valuation.md       # Prototype implementation (to be extracted)
│
├── src/
│   └── financial_calculator/
│       ├── __init__.py
│       │
│       ├── tax/              # Tax calculation modules
│       │   ├── __init__.py
│       │   ├── brackets.py   # Tax bracket definitions and data
│       │   ├── federal.py    # Federal tax calculations
│       │   ├── california.py # California tax calculations
│       │   ├── amt.py        # AMT calculations (federal & CA)
│       │   ├── salt.py       # SALT deduction cap logic
│       │   ├── deductions.py # Standard deduction handling
│       │   ├── inflation.py  # Inflation adjustments for brackets
│       │   └── amt_crossover.py # AMT crossover point calculator
│       │
│       ├── equity/           # Equity type calculations
│       │   ├── __init__.py
│       │   ├── base.py       # Base equity class/interfaces
│       │   ├── iso.py        # ISO tax calculations
│       │   ├── nso.py        # NSO tax calculations
│       │   ├── rsu.py        # RSU tax calculations
│       │   ├── vesting.py    # Vesting schedule calculations
│       │   └── qsbs.py       # QSBS eligibility and exclusion
│       │
│       ├── scenarios/        # Scenario modeling
│       │   ├── __init__.py
│       │   ├── models.py     # Scenario data models
│       │   ├── calculator.py # Scenario orchestration
│       │   ├── templates.py  # Pre-defined scenario templates
│       │   ├── multi_year.py # Multi-year horizon data models
│       │   ├── horizon_calculator.py # Multi-year calculation engine
│       │   └── uncertainty_calculator.py # Uncertainty-aware scenarios
│       │
│       ├── ui/               # User interface
│       │   ├── __init__.py
│       │   ├── input.py      # Input collection and validation
│       │   ├── output.py     # Results presentation
│       │   ├── cli.py        # CLI interface
│       │   ├── config.py     # Configuration file parsing
│       │   └── visualization.py # Charts and graphs
│       │
│       ├── api/              # Programmatic API
│       │   ├── __init__.py
│       │   ├── calculator.py # Main calculation API
│       │   └── optimizer.py  # Optimization API
│       │
│       ├── uncertainty/      # Uncertainty modeling
│       │   ├── __init__.py
│       │   ├── distributions.py # Distribution types
│       │   ├── monte_carlo.py   # Monte Carlo simulation
│       │   ├── sensitivity.py  # Sensitivity analysis
│       │   ├── risk_metrics.py  # Risk calculations
│       │   └── wrapper.py    # Uncertainty wrapper utilities
│       │
│       └── utils/            # Utilities
│           ├── __init__.py
│           ├── dates.py      # Date utilities
│           └── validation.py # Input validation helpers
│
├── tests/                    # Test suite (275 tests, 87% coverage)
│   ├── __init__.py
│   ├── test_tax/            # Tax calculation tests
│   ├── test_equity/         # Equity calculation tests
│   ├── test_scenarios/     # Scenario modeling tests
│   ├── test_ui/             # UI component tests
│   ├── test_api/            # API tests
│   ├── test_uncertainty/    # Uncertainty modeling tests
│   └── test_utils/          # Utility tests
│
└── docs/                     # Documentation
    ├── user_guide.md        # Comprehensive user guide
    ├── api_reference.md      # API reference documentation
    └── examples/             # Example configuration files
```

### Files {#project-map-files}

- **main.py**: Entry point for the financial calculator CLI application. See [ui/cli.py](src/financial_calculator/ui/cli.py) for CLI implementation.

- **pyproject.toml**: Python project configuration file managed by UV. Defines dependencies, Python version requirements, and project metadata.

- **README.md**: Project documentation with quick start guide. See [docs/user_guide.md](docs/user_guide.md) for comprehensive documentation.

- **AGENTS.md**: This file. Contains project overview, coding guidelines, project structure, and current status.

- **RESEARCH.md**: Comprehensive research document covering:
  - Strategic equity compensation planning for California startup employees (2025-2030)
  - OBBBA (One Big Beautiful Bill Act) tax framework analysis
  - Federal and California tax brackets for 2025
  - AMT (Alternative Minimum Tax) mechanics and crossover point calculations
  - QSBS (Qualified Small Business Stock) considerations
  - Strategic scenarios: Early Bird, Conservative Vest, Cashless Trap
  - Risk mitigation and liquidity management strategies

- **Equity_Valuation.md**: Prototype implementation containing working Python code embedded in markdown. **Status**: Legacy prototype - functionality has been extracted to proper modules.

#### Tax Calculation Modules

- **[tax/brackets.py](src/financial_calculator/tax/brackets.py)**: Tax bracket definitions for 2023 and 2025 (OBBBA), with inflation adjustments for 2026-2030. Provides `get_federal_brackets()` and `get_california_brackets()` functions.

- **[tax/federal.py](src/financial_calculator/tax/federal.py)**: Federal tax calculations including `calculate_ordinary_income_tax()` and `calculate_capital_gains_tax()` with proper bracket stacking logic.

- **[tax/california.py](src/financial_calculator/tax/california.py)**: California tax calculations. Capital gains are taxed as ordinary income. Includes MHSA surcharge handling.

- **[tax/amt.py](src/financial_calculator/tax/amt.py)**: Federal and California AMT calculations with OBBBA 50% phase-out rate (2025+).

- **[tax/amt_crossover.py](src/financial_calculator/tax/amt_crossover.py)**: AMT crossover point calculator - finds maximum ISO spread without triggering AMT.

- **[tax/salt.py](src/financial_calculator/tax/salt.py)**: SALT deduction cap logic ($40k individual, $80k joint) with phase-out at $500k MAGI.

- **[tax/deductions.py](src/financial_calculator/tax/deductions.py)**: Standard deduction handling and AMT add-back logic.

- **[tax/inflation.py](src/financial_calculator/tax/inflation.py)**: Inflation adjustments for tax brackets (4% for lower brackets, 2.3% for higher brackets, 2026-2030).

#### Equity Calculation Modules

- **[equity/base.py](src/financial_calculator/equity/base.py)**: Base `EquityCalculator` abstract class and `EquityCalculationResult` dataclass for standardized output.

- **[equity/vesting.py](src/financial_calculator/equity/vesting.py)**: Vesting schedule calculations with support for monthly, quarterly, and annual vesting, including cliff periods.

- **[equity/iso.py](src/financial_calculator/equity/iso.py)**: ISO tax calculations including qualifying/disqualifying disposition logic, AMT preference items, dual basis tracking, and QSBS integration.

- **[equity/nso.py](src/financial_calculator/equity/nso.py)**: NSO tax calculations with ordinary income recognition at exercise and capital gains on appreciation.

- **[equity/rsu.py](src/financial_calculator/equity/rsu.py)**: RSU tax calculations with ordinary income at vesting and capital gains on post-vesting appreciation.

- **[equity/qsbs.py](src/financial_calculator/equity/qsbs.py)**: QSBS eligibility checking (5-year holding period, C-Corp validation, etc.) and exclusion calculations (federal: up to $10M or 10x basis; California: no exclusion).

#### Scenario Modeling Modules

- **[scenarios/models.py](src/financial_calculator/scenarios/models.py)**: Data models for scenarios including `EquityGrant`, `VestingSchedule`, `ExerciseScenario`, `PersonalInfo`, `Scenario`, `QSBSInfo`, and `ISOOptions`.

- **[scenarios/calculator.py](src/financial_calculator/scenarios/calculator.py)**: Scenario orchestration with `calculate_scenario()` and `calculate_multiple_scenarios()` functions, plus scenario comparison utilities.

- **[scenarios/templates.py](src/financial_calculator/scenarios/templates.py)**: Pre-defined scenario templates: "Early Bird" (early exercise + 83(b)), "Conservative Vest", and "Cashless Trap".

- **[scenarios/multi_year.py](src/financial_calculator/scenarios/multi_year.py)**: Multi-year horizon data models: `EquityEvent`, `EquityGrantTimeline`, `YearlyTaxSummary`, `MultiYearHorizon`.

- **[scenarios/horizon_calculator.py](src/financial_calculator/scenarios/horizon_calculator.py)**: Multi-year calculation engine with `calculate_multi_year_horizon()`, `add_equity_refresh()`, and `get_horizon_summary()`.

- **[scenarios/uncertainty_calculator.py](src/financial_calculator/scenarios/uncertainty_calculator.py)**: Uncertainty-aware scenario calculations with `calculate_scenario_with_uncertainty()`.

#### User Interface Modules

- **[ui/input.py](src/financial_calculator/ui/input.py)**: Input validation functions for dates, numbers, equity types, filing status, etc. Includes `create_scenario_from_dict()`.

- **[ui/output.py](src/financial_calculator/ui/output.py)**: Output formatting functions for currency, percentages, calculation results, scenario comparisons, and AMT insights.

- **[ui/cli.py](src/financial_calculator/ui/cli.py)**: Command-line interface with `calculate`, `scenarios`, and `interactive` commands. Uses argparse.

- **[ui/config.py](src/financial_calculator/ui/config.py)**: Configuration file parsing (JSON/YAML) with validation and `create_scenario_from_config()`.

- **[ui/visualization.py](src/financial_calculator/ui/visualization.py)**: Visualization functions using matplotlib: tax liability over time, scenario comparisons, AMT crossover analysis, net proceeds heatmaps, uncertainty distributions.

#### API Modules

- **[api/calculator.py](src/financial_calculator/api/calculator.py)**: Main programmatic API with `Calculator` class providing `calculate()` and `calculate_with_uncertainty()` methods.

- **[api/optimizer.py](src/financial_calculator/api/optimizer.py)**: Optimization framework with `Optimizer` class supporting `maximize_net_proceeds()` and `minimize_tax_burden()` objectives using grid search.

#### Uncertainty Modeling Modules

- **[uncertainty/distributions.py](src/financial_calculator/uncertainty/distributions.py)**: Distribution classes: `NormalDistribution`, `LogNormalDistribution`, `UniformDistribution`, `TriangularDistribution`, `RangeDistribution`, `CustomDistribution`.

- **[uncertainty/monte_carlo.py](src/financial_calculator/uncertainty/monte_carlo.py)**: Monte Carlo simulation engine with `run_monte_carlo()` function and `MonteCarloResult` dataclass.

- **[uncertainty/sensitivity.py](src/financial_calculator/uncertainty/sensitivity.py)**: Sensitivity analysis with `one_at_a_time_sensitivity()` and `sobol_sensitivity()` functions.

- **[uncertainty/risk_metrics.py](src/financial_calculator/uncertainty/risk_metrics.py)**: Risk calculations: `calculate_var()`, `calculate_cvar()`, `calculate_sharpe_ratio()`, `calculate_statistics()`.

- **[uncertainty/wrapper.py](src/financial_calculator/uncertainty/wrapper.py)**: Uncertainty wrapper utilities with `make_uncertain()` function and `UncertainValue` dataclass for representing values with uncertainty.

#### Utility Modules

- **[utils/dates.py](src/financial_calculator/utils/dates.py)**: Date utilities: `parse_date()`, `format_date()`, `get_tax_year()`, `years_between()`.

- **[utils/validation.py](src/financial_calculator/utils/validation.py)**: Input validation helpers: `validate_positive()`, `validate_non_negative()`, `validate_in_range()`, `validate_one_of()`.

#### Documentation

- **[docs/user_guide.md](docs/user_guide.md)**: Comprehensive user guide with installation, basic usage, CLI usage, configuration file format, key concepts, advanced features, common scenarios, limitations, and disclaimers.

- **[docs/api_reference.md](docs/api_reference.md)**: API reference documentation for developers including Calculator API, scenario models, tax/equity calculation functions, optimization, uncertainty modeling, multi-year planning, QSBS, and best practices.

- **[docs/examples/](docs/examples/)**: Example configuration files:
  - `basic_iso_scenario.yaml`: Basic ISO exercise scenario
  - `early_bird_83b.yaml`: Early exercise with 83(b) election
  - `multiple_fmv_scenarios.yaml`: Comparing multiple FMV scenarios
  - `optimization_example.yaml`: Optimization scenario

## Current Status {#current-status}

**✅ Core Implementation Complete**: All major features implemented and functional

- ✅ **Project Structure**: Proper Python package with modular design
- ✅ **Tax Calculations**: Federal and California tax engine with OBBBA support (2023-2030)
- ✅ **Equity Calculations**: ISO, NSO, RSU with QSBS support
- ✅ **AMT Calculations**: Federal and California AMT with crossover point calculator
- ✅ **Scenario Modeling**: Multi-scenario comparison and templates
- ✅ **Uncertainty Modeling**: Monte Carlo, distributions, sensitivity analysis
- ✅ **User Interface**: CLI, input validation, output formatting, visualization
- ✅ **Multi-Year Modeling**: Horizon tracking and cumulative taxes
- ✅ **Optimization**: Basic optimizers for net proceeds and tax minimization
- ✅ **Testing**: 275 tests passing, 87% coverage
- ✅ **Documentation**: User guide, API reference, and examples complete
- 📋 **Data Maintenance**: Ongoing (Phase 15)

## Key Technical Decisions {#technical-decisions}

1. **Package Structure**: Use `src/` layout for proper package distribution. All code in `src/financial_calculator/` with clear module separation.

2. **Tax Year Handling**: Dynamic tax year selection based on transaction dates. Tax brackets stored in year-keyed dictionaries with proper inflation adjustments. See [tax/brackets.py](src/financial_calculator/tax/brackets.py) and [tax/inflation.py](src/financial_calculator/tax/inflation.py).

3. **AMT Calculation**: Separate federal and California AMT calculations. OBBBA changes require 50% phase-out rate (not 25%), updated exemption amounts, and lower phase-out thresholds. See [tax/amt.py](src/financial_calculator/tax/amt.py).

4. **California Tax Treatment**: California capital gains taxed as ordinary income. MHSA surcharge (1%) applies over $1M. QSBS exclusion does NOT apply in California. See [tax/california.py](src/financial_calculator/tax/california.py).

5. **Equity Type Design**: Use base classes/interfaces for common patterns, but separate modules for each equity type to handle unique tax rules. See [equity/base.py](src/financial_calculator/equity/base.py).

6. **Scenario Modeling**: Support multiple future FMV scenarios with proper date interpolation. Support multi-year horizons for optimization. See [scenarios/calculator.py](src/financial_calculator/scenarios/calculator.py).

7. **Uncertainty Modeling**: All calculations incorporate uncertainty. Inputs can be point estimates, ranges, or distributions. Outputs include confidence intervals, risk metrics, and sensitivity analysis. Monte Carlo simulation used for uncertainty propagation. See [uncertainty/](src/financial_calculator/uncertainty/) modules.

## Interface Design {#interface-design}

The application supports three primary use cases. See [docs/user_guide.md](docs/user_guide.md) and [docs/api_reference.md](docs/api_reference.md) for detailed usage examples.

### Use Case 1: Single Calculation

Run a calculation with a specific set of parameters.

- **Programmatic API**: See [api/calculator.py](src/financial_calculator/api/calculator.py) - `Calculator.calculate()` and `Calculator.calculate_with_uncertainty()`
- **CLI**: See [ui/cli.py](src/financial_calculator/ui/cli.py) - `financial-calculator calculate` command
- **Configuration File**: YAML/JSON format - see [docs/examples/](docs/examples/) for examples

### Use Case 2: Parameter Sweeps

Run calculations over ranges of parameters to explore scenarios.

- **Programmatic API**: See [scenarios/calculator.py](src/financial_calculator/scenarios/calculator.py) - `calculate_multiple_scenarios()`
- **CLI**: See [ui/cli.py](src/financial_calculator/ui/cli.py) - `financial-calculator scenarios` command
- **Configuration File**: See [docs/examples/multiple_fmv_scenarios.yaml](docs/examples/multiple_fmv_scenarios.yaml)

### Use Case 3: Optimization

Find optimal exercise/sale strategy for a specific objective.

- **Programmatic API**: See [api/optimizer.py](src/financial_calculator/api/optimizer.py) - `Optimizer.maximize_net_proceeds()` and `Optimizer.minimize_tax_burden()`
- **Configuration File**: See [docs/examples/optimization_example.yaml](docs/examples/optimization_example.yaml)

### Uncertainty Modeling

All calculations support uncertainty modeling. See [uncertainty/](src/financial_calculator/uncertainty/) modules and [docs/api_reference.md](docs/api_reference.md) for details on:

- Input uncertainty: Point estimates, ranges, distributions (Normal, LogNormal, Uniform, Triangular, Custom)
- Output uncertainty: Confidence intervals, percentiles, risk metrics (VaR, CVaR, Sharpe ratio)
- Monte Carlo simulation: Default 10,000 samples, configurable
- Sensitivity analysis: Sobol indices, one-at-a-time sensitivity

## Research Insights {#research-insights}

Based on [RESEARCH.md](RESEARCH.md), the following insights guide implementation:

1. **Early Exercise Strategy**: For new grants, early exercise with 83(b) election is often optimal, especially for QSBS eligibility. Calculator highlights this in templates.

2. **AMT Crossover Point**: Critical for ISO holders. Calculator provides `calculate_amt_crossover_point()` to find maximum spread without triggering AMT.

3. **California Tax Impact**: State taxes consume ~13.3% of gains, significantly impacting net proceeds. Clearly communicated in results.

4. **SALT Deduction Phase-Out**: The $40k SALT cap phases out at $500k MAGI, creating a "deduction cliff" that increases effective marginal rates. Modeled in [tax/salt.py](src/financial_calculator/tax/salt.py).

5. **QSBS California Gap**: Federal QSBS exclusion doesn't apply in California - clearly communicated to users with warnings in results.

6. **OBBBA AMT Changes**: The 50% phase-out rate (vs 25%) makes AMT much more likely for high earners. Effective marginal rate can reach 42% in the danger zone. Implemented in [tax/amt.py](src/financial_calculator/tax/amt.py).

## Ongoing Work {#ongoing-work}

**Data Maintenance** (Continuous):

- Monitor IRS/FTB for tax bracket releases
- Update tax brackets when official data available
- Monitor for 2026-2030 bracket updates
- Keep abreast of tax law changes
- Validate calculations against official sources

## Future Enhancements {#future-enhancements}

Optional enhancements that can wait:

1. Advanced optimization methods (genetic algorithm, simulated annealing, gradient descent)
2. Risk-adjusted optimization objectives
3. Sensitivity tornado diagrams
4. PDF export capabilities
5. CI/CD pipeline
6. Performance benchmarks
7. Property-based testing (Hypothesis)
8. FAQ and developer documentation
9. Configuration file format for uncertainty specifications
