"""AMT Crossover Point Calculator.

Calculates the maximum ISO spread that can be exercised without triggering
additional AMT liability beyond regular tax.
"""

from dataclasses import dataclass

from financial_calculator.scenarios.models import FilingStatus
from financial_calculator.tax import amt, deductions, federal, salt
from financial_calculator.tax.brackets import get_federal_brackets


@dataclass
class AMTCrossoverResult:
    """Result of AMT crossover point calculation."""

    max_iso_spread: float
    """Maximum ISO spread (bargain element) that can be exercised without triggering AMT."""

    regular_tax: float
    """Regular tax on base income."""

    tmt_at_crossover: float
    """Tentative Minimum Tax at the crossover point."""

    amti_at_crossover: float
    """Alternative Minimum Taxable Income at the crossover point."""

    exemption_used: float
    """AMT exemption amount used at the crossover point."""

    in_phase_out_range: bool
    """Whether the crossover point is in the AMT exemption phase-out range."""

    effective_marginal_rate: float
    """Effective marginal AMT rate at the crossover point."""


def calculate_amt_crossover_point(
    annual_income: float,
    deductions_amount: float,
    salt_paid: float,
    filing_status: FilingStatus,
    tax_year: int,
    tolerance: float = 1.0,
    max_iterations: int = 100,
) -> AMTCrossoverResult:
    """Calculate the maximum ISO spread that can be exercised without triggering AMT.

    This solves for the point where Regular Tax = Tentative Minimum Tax (TMT),
    which is the "free lunch" of ISO exercise - you can exercise up to this
    amount without paying incremental tax.

    The calculation is iterative because the AMT exemption is a function of
    AMTI itself (due to the phase-out), creating a circular dependency.

    Args:
        annual_income: Annual ordinary income (salary, bonus, etc.)
        deductions_amount: Total deductions (excluding SALT, which is calculated separately)
        salt_paid: Total state and local taxes paid
        filing_status: Tax filing status
        tax_year: Tax year for calculations
        tolerance: Convergence tolerance in dollars (default $1)
        max_iterations: Maximum iterations for solver (default 100)

    Returns:
        AMTCrossoverResult with maximum spread and calculation details

    Raises:
        ValueError: If calculation fails to converge or inputs are invalid
    """
    # Step 1: Calculate Regular Tax on base income
    # First, calculate SALT deduction
    magi = annual_income  # For simplicity, using annual income as MAGI
    salt_deduction = salt.calculate_salt_deduction(salt_paid, magi, filing_status, tax_year)

    # Calculate regular taxable income
    total_deductions = deductions_amount + salt_deduction
    regular_taxable_income = max(0.0, annual_income - total_deductions)

    # Calculate regular tax
    regular_tax = federal.calculate_ordinary_income_tax(
        regular_taxable_income, filing_status, tax_year
    )

    # Step 2: Calculate Base AMTI (without ISO spread)
    standard_deduction = deductions.get_standard_deduction(filing_status, tax_year)
    base_amti = (
        regular_taxable_income + standard_deduction + salt_deduction  # SALT is added back for AMT
    )

    # Step 3: Solve iteratively for the spread where TMT = Regular Tax
    # We use binary search to find the spread

    # Get AMT parameters
    brackets = get_federal_brackets(tax_year)
    amt_data = brackets["amt"]
    base_exemption = amt_data["exemption"].get(filing_status)
    phase_out_threshold = amt_data["exemption_phase_out"].get(filing_status)
    phase_out_rate = amt_data.get("phase_out_rate", 0.25)
    amt_rates = amt_data["rates"]

    if base_exemption is None or phase_out_threshold is None:
        raise ValueError(f"Invalid filing status: {filing_status} for AMT.")

    # Check TMT at $0 spread to see if we're already in AMT
    tmt_at_zero = amt.calculate_federal_amt(
        regular_taxable_income=regular_taxable_income,
        amt_preference_items=0.0,
        filing_status=filing_status,
        tax_year=tax_year,
        standard_deduction_used=standard_deduction,
        salt_deduction_used=salt_deduction,
    )

    # If TMT > Regular Tax at $0, there's no "free" spread
    # The crossover point is negative (we're already paying AMT)
    if tmt_at_zero >= regular_tax:
        # Calculate how much we'd need to reduce income to get to crossover
        # This is a negative spread scenario - not really applicable
        # But we can still calculate the theoretical crossover
        return AMTCrossoverResult(
            max_iso_spread=0.0,
            regular_tax=regular_tax,
            tmt_at_crossover=tmt_at_zero,
            amti_at_crossover=base_amti,
            exemption_used=base_exemption
            if base_amti <= phase_out_threshold
            else max(0.0, base_exemption - (base_amti - phase_out_threshold) * phase_out_rate),
            in_phase_out_range=base_amti > phase_out_threshold,
            effective_marginal_rate=0.26,  # First bracket rate
        )

    # Binary search bounds
    # Lower bound: 0 (no spread)
    # Upper bound: estimate based on exemption and phase-out
    # We can exercise up to roughly the exemption amount before hitting phase-out
    # Then additional spread is possible in phase-out range
    # Conservative estimate: exemption + phase-out range buffer
    if base_amti < phase_out_threshold:
        # Room before phase-out
        room_before_phaseout = phase_out_threshold - base_amti
        upper_bound = min(room_before_phaseout + base_exemption, base_exemption * 3)
    else:
        # Already in phase-out, less room available
        upper_bound = base_exemption

    # Binary search for the crossover point
    low = 0.0
    high = upper_bound
    best_spread = 0.0
    best_tmt = tmt_at_zero

    for iteration in range(max_iterations):
        # Test midpoint
        test_spread = (low + high) / 2.0

        # Calculate AMTI with this spread
        test_amti = base_amti + test_spread

        # Calculate exemption (with phase-out)
        if test_amti <= phase_out_threshold:
            # Not in phase-out range
            effective_exemption = base_exemption
            in_phase_out = False
        else:
            # In phase-out range
            exemption_reduction = (test_amti - phase_out_threshold) * phase_out_rate
            effective_exemption = max(0.0, base_exemption - exemption_reduction)
            in_phase_out = True

        # Calculate TMT using the AMT calculation function
        # We need to work backwards: TMT is calculated from AMTI
        # But we need to provide regular_taxable_income and amt_preference_items

        # The AMTI = regular_taxable_income + standard_deduction + salt_deduction + spread
        # So: spread = test_spread, and regular_taxable_income is already known
        # The amt_preference_items is the spread
        # But wait - the AMT function adds back standard deduction and SALT
        # So we need to pass regular_taxable_income WITHOUT those deductions

        # Actually, let's recalculate: for AMT, we start with regular taxable income
        # Then add back standard deduction and SALT
        # Then add AMT preference items (the spread)
        # So: regular_taxable_income_for_amt = regular_taxable_income (already has deductions)
        # amt_preference_items = test_spread

        tmt = amt.calculate_federal_amt(
            regular_taxable_income=regular_taxable_income,
            amt_preference_items=test_spread,
            filing_status=filing_status,
            tax_year=tax_year,
            standard_deduction_used=standard_deduction,
            salt_deduction_used=salt_deduction,
        )

        # Compare TMT to Regular Tax
        tmt_diff = tmt - regular_tax

        # Check convergence
        if abs(tmt_diff) < tolerance:
            best_spread = test_spread
            best_tmt = tmt
            break

        # Update search bounds
        if tmt < regular_tax:
            # TMT is too low, we can exercise more
            low = test_spread
            best_spread = test_spread
            best_tmt = tmt
        else:
            # TMT is too high, we need less spread
            high = test_spread

        # Check if bounds are too close
        if high - low < tolerance:
            break

    if iteration >= max_iterations - 1:
        raise ValueError(
            f"AMT crossover calculation failed to converge after {max_iterations} iterations."
        )

    # Calculate final values for the best spread
    final_amti = base_amti + best_spread

    # Recalculate exemption for final AMTI
    if final_amti <= phase_out_threshold:
        final_exemption = base_exemption
        in_phase_out_final = False
    else:
        exemption_reduction = (final_amti - phase_out_threshold) * phase_out_rate
        final_exemption = max(0.0, base_exemption - exemption_reduction)
        in_phase_out_final = True

    # Calculate effective marginal rate
    # This is the rate on the last dollar of spread
    if best_spread > 0:
        # Test with one more dollar
        test_amti_plus_one = final_amti + 1.0
        if test_amti_plus_one <= phase_out_threshold:
            test_exemption = base_exemption
        else:
            test_exemption_reduction = (test_amti_plus_one - phase_out_threshold) * phase_out_rate
            test_exemption = max(0.0, base_exemption - test_exemption_reduction)

        test_net_amti = max(0.0, test_amti_plus_one - test_exemption)

        # Calculate TMT on the extra dollar
        # For simplicity, use the first bracket rate (26%)
        # This is approximate but close enough for the marginal rate
        marginal_tmt = 1.0 * 0.26  # First bracket rate

        # If in phase-out, add the exemption reduction effect
        if in_phase_out_final:
            # Losing exemption adds to the effective rate
            exemption_loss = phase_out_rate * 0.26  # 50% * 26% = 13%
            marginal_tmt += exemption_loss

        effective_marginal_rate = marginal_tmt / 1.0
    else:
        effective_marginal_rate = 0.0

    return AMTCrossoverResult(
        max_iso_spread=best_spread,
        regular_tax=regular_tax,
        tmt_at_crossover=best_tmt,
        amti_at_crossover=final_amti,
        exemption_used=final_exemption,
        in_phase_out_range=in_phase_out_final,
        effective_marginal_rate=effective_marginal_rate,
    )
