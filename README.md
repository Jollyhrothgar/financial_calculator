# Financial Calculator

A comprehensive Python tool for modeling equity compensation scenarios and calculating tax implications for startup employees, with a focus on California tax considerations.

## Features

- **Equity Types**: Support for ISOs, NSOs, and RSUs
- **Tax Calculations**: Federal and California tax calculations (2023-2030)
- **AMT Modeling**: Federal and California AMT with crossover point analysis
- **QSBS Support**: Eligibility checking and federal exclusion calculations (with California gap warnings)
- **Multi-Year Planning**: Model equity refreshes and cumulative tax burden
- **Uncertainty Modeling**: Monte Carlo simulation for probabilistic scenarios
- **Optimization**: Find tax-efficient exercise/sale strategies
- **CLI Interface**: Easy-to-use command-line interface
- **Programmatic API**: Full Python API for integration

## Quick Start

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd financial_calculator

# Run setup script (installs UV and dependencies)
./script/setup
```

That's it! The setup script handles everything.

### Basic Usage

**Simplest way (recommended):**
```bash
# Run an example
./script/example

# Interactive mode
./script/interactive

# Use a config file
./script/calculate scenario.yaml
```

**Alternative (direct Python):**
```bash
# Interactive mode
uv run python main.py interactive

# From config file
uv run python main.py calculate --config scenario.yaml
```

### Example Configuration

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

## Documentation

- **[User Guide](docs/user_guide.md)**: Comprehensive guide with installation, usage, and examples
- **[API Reference](docs/api_reference.md)**: Detailed API documentation for programmatic use
- **[Examples](docs/examples/)**: Sample configuration files and use cases

## Key Capabilities

### Tax Calculations

- Federal ordinary income and capital gains tax (2023-2030)
- California state tax (capital gains taxed as ordinary income)
- Federal and California AMT with OBBBA updates
- SALT deduction cap and phase-out modeling
- Standard deduction handling

### Equity-Specific Features

- **ISOs**: Qualifying/disqualifying disposition logic, AMT preference items, dual basis tracking
- **NSOs**: Ordinary income at exercise, capital gains on appreciation
- **RSUs**: Ordinary income at vesting, capital gains on appreciation
- **QSBS**: Eligibility checking, federal exclusion (up to $10M or 10x basis), California non-conformity warnings

### Advanced Features

- **AMT Crossover Point**: Calculate maximum ISO spread without triggering AMT
- **Multi-Year Planning**: Model equity refreshes, cumulative taxes, AMT credit carryforward
- **Uncertainty Modeling**: Monte Carlo simulation with distributions (Normal, LogNormal, Uniform, Triangular, Custom)
- **Risk Metrics**: VaR, CVaR, Sharpe ratio, confidence intervals
- **Optimization**: Maximize net proceeds or minimize tax burden with constraints

## Project Status

**Core Implementation**: ✅ Complete
- All major features implemented and functional
- 169 tests passing with 64% code coverage
- Comprehensive test suite covering all core functionality

**Current Phase**: Documentation and maintenance
- User documentation: ✅ Complete
- API reference: ✅ Complete
- Example scenarios: ✅ Complete
- Ongoing: Tax bracket updates, validation

## Important Disclaimers

**⚠️ This calculator is for educational and planning purposes only. It is not tax, legal, or financial advice. Always consult with a qualified tax professional before making decisions about equity compensation.**

### Known Limitations

- Tax bracket data for 2025+ uses OBBBA projections (official data may differ)
- Simplified assumptions (standard deduction only, no other income sources)
- AMT credit carryforward uses simplified calculation
- QSBS eligibility checks are basic (full eligibility requires legal review)
- California state taxes only (other states not supported)

## Development

### Running Tests

```bash
# Run all tests
uv run pytest tests/

# With coverage
uv run pytest tests/ --cov=src/financial_calculator --cov-report=html

# Specific test file
uv run pytest tests/test_tax_federal.py -v
```

### Code Quality

```bash
# Type checking
uv run mypy src/

# Linting
uv run ruff check src/
uv run black --check src/

# Formatting
uv run black src/
```

## Contributing

Contributions are welcome! Please see the project's contributing guidelines (to be added).

## License

[License information to be added]

## Support

For questions, issues, or feature requests, please use the project's issue tracker.


