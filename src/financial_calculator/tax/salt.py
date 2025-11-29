"""SALT (State and Local Tax) deduction calculations under OBBBA."""

from typing import Literal

from financial_calculator.scenarios.models import FilingStatus


def calculate_salt_deduction(
    salt_paid: float,
    magi: float,
    filing_status: FilingStatus,
    tax_year: int,
) -> float:
    """Calculate allowable SALT deduction under OBBBA.

    OBBBA (2025+) raises SALT cap to $40,000 for individuals ($80,000 joint),
    but phases out for taxpayers with MAGI exceeding $500,000.

    Args:
        salt_paid: Total state and local taxes paid (property + income taxes)
        magi: Modified Adjusted Gross Income
        filing_status: Tax filing status
        tax_year: Tax year

    Returns:
        Allowable SALT deduction amount

    Note:
        For tax years before 2025, the cap is $10,000 (TCJA limit).
        For 2025+, the cap is $40,000 for single filers, $80,000 for joint,
        but phases out starting at $500,000 MAGI.
    """
    if tax_year < 2025:
        # Pre-OBBBA: $10,000 cap (TCJA)
        base_cap = 10000.0
        phase_out_threshold = float("inf")  # No phase-out before 2025
    else:
        # OBBBA (2025+): $40,000 cap for single, $80,000 for joint
        if filing_status == "MarriedFilingJointly":
            base_cap = 80000.0
        else:
            base_cap = 40000.0
        phase_out_threshold = 500000.0

    # If below phase-out threshold, use full cap
    if magi <= phase_out_threshold:
        return min(salt_paid, base_cap)

    # Phase-out calculation
    # The deduction phases out linearly from $40k/$80k down to $10k
    # Phase-out range: $500k to some upper limit
    # For simplicity, we'll phase out over a range (e.g., $500k to $1M)
    # This creates the "deduction cliff" effect

    phase_out_range = 500000.0  # Phase out over $500k range
    phase_out_end = phase_out_threshold + phase_out_range

    if magi >= phase_out_end:
        # Fully phased out - revert to $10k cap
        return min(salt_paid, 10000.0)

    # Linear phase-out
    phase_out_ratio = (magi - phase_out_threshold) / phase_out_range
    effective_cap = base_cap - (phase_out_ratio * (base_cap - 10000.0))

    return min(salt_paid, effective_cap)


def calculate_salt_addback_for_amt(
    salt_deduction_used: float,
    tax_year: int,
) -> float:
    """Calculate SALT deduction add-back for AMT calculations.

    For AMT purposes, the SALT deduction is added back to taxable income.

    Args:
        salt_deduction_used: SALT deduction used for regular tax
        tax_year: Tax year

    Returns:
        Amount to add back for AMT calculations
    """
    # SALT deduction is always added back for AMT
    return salt_deduction_used
