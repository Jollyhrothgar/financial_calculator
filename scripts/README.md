# Scripts to Rule Them All

This directory contains standardized scripts for common tasks, following the ["Scripts to Rule Them All"](https://github.com/github/scripts-to-rule-them-all) pattern.

## Available Scripts

### `setup`
Initial project setup - installs dependencies.

```bash
./script/setup
```

### `test`
Run the test suite.

```bash
./script/test
./script/test tests/test_tax_federal.py  # Run specific test file
./script/test -v                          # Verbose output
```

### `calculate`
Run a calculation. Simplest interface for using the calculator.

```bash
./script/calculate                        # Interactive mode
./script/calculate config.yaml            # Use config file
./script/calculate config.yaml --show-amt-insights
```

### `interactive`
Interactive mode - guided prompts for entering scenario data.

```bash
./script/interactive
```

### `scenarios`
Calculate multiple scenarios with different FMV values.

```bash
./script/scenarios config.yaml
```

### `example`
Run an example calculation from the examples directory.

```bash
./script/example                          # Uses basic_iso_scenario.yaml
./script/example docs/examples/early_bird_83b.yaml
```

### `console`
Open a Python REPL with the calculator pre-loaded.

```bash
./script/console
```

## Quick Start

1. **Setup the project:**
   ```bash
   ./script/setup
   ```

2. **Run an example:**
   ```bash
   ./script/example
   ```

3. **Try interactive mode:**
   ```bash
   ./script/interactive
   ```

4. **Or use a config file:**
   ```bash
   ./script/calculate docs/examples/basic_iso_scenario.yaml
   ```

## Why Scripts?

- **Consistency**: Same interface across all environments
- **Simplicity**: No need to remember `uv run python main.py ...`
- **Discoverability**: `ls scripts/` shows all available commands
- **Portability**: Works the same way for all users

