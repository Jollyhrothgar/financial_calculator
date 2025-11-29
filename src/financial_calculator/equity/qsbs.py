"""QSBS (Qualified Small Business Stock) eligibility and exclusion calculations."""

from dataclasses import dataclass
from datetime import date, timedelta

from financial_calculator.utils.dates import years_between


@dataclass
class QSBSEligibility:
    """QSBS eligibility information."""

    is_eligible: bool
    """Whether the stock qualifies for QSBS treatment."""

    holding_period_years: float
    """Number of years the stock has been held."""

    meets_5_year_requirement: bool
    """Whether the 5-year holding period requirement is met."""

    is_c_corp: bool
    """Whether the issuer is a C-Corporation."""

    gross_assets_under_50m: bool
    """Whether the corporation has gross assets under $50M."""

    acquired_at_issuance: bool
    """Whether the stock was acquired at original issuance."""

    issues: list[str]
    """List of issues preventing QSBS eligibility."""


@dataclass
class QSBSExclusionResult:
    """Result of QSBS exclusion calculation."""

    federal_exclusion_amount: float
    """Amount of capital gain excluded from federal tax."""

    federal_taxable_gain: float
    """Amount of capital gain subject to federal tax."""

    california_taxable_gain: float
    """Amount of capital gain subject to California tax (no exclusion)."""

    exclusion_limit_applied: str
    """Which limit applied: '10m' or '10x_basis'."""

    california_gap_warning: bool
    """Whether to warn about California tax gap."""


def check_qsbs_eligibility(
    grant_date: date,
    exercise_date: date,
    sale_date: date,
    is_c_corp: bool,
    gross_assets_under_50m: bool,
    acquired_at_issuance: bool,
    section_83b_election: bool = False,
    section_83b_election_date: date | None = None,
) -> QSBSEligibility:
    """Check QSBS eligibility for stock.

    QSBS eligibility requires:
    1. Issued by a domestic C-Corporation with gross assets under $50 million
    2. Acquired at original issuance (not secondary)
    3. Held for at least 5 years

    For Section 83(b) elections:
    - If 83(b) election was made within 30 days of exercise, the holding period
      starts at the exercise date (or grant date if exercised at grant)
    - Otherwise, holding period typically starts at vesting

    Args:
        grant_date: Date the equity was granted
        exercise_date: Date the equity was exercised (for ISOs/NSOs)
        sale_date: Date the stock will be sold
        is_c_corp: Whether the issuer is a C-Corporation
        gross_assets_under_50m: Whether the corporation has gross assets under $50M
        acquired_at_issuance: Whether the stock was acquired at original issuance
        section_83b_election: Whether a Section 83(b) election was made
        section_83b_election_date: Date the 83(b) election was filed (must be within 30 days of exercise)

    Returns:
        QSBSEligibility with eligibility status and details
    """
    issues: list[str] = []

    # Check C-Corporation requirement
    if not is_c_corp:
        issues.append("Stock must be issued by a C-Corporation")

    # Check gross assets requirement
    if not gross_assets_under_50m:
        issues.append("Corporation must have gross assets under $50 million")

    # Check acquisition at issuance
    if not acquired_at_issuance:
        issues.append("Stock must be acquired at original issuance (not secondary)")

    # Determine holding period start date
    if section_83b_election:
        if section_83b_election_date is None:
            # Default to exercise date if election date not provided
            holding_period_start = exercise_date
        else:
            # Validate 83(b) election was filed within 30 days of exercise
            days_between = (section_83b_election_date - exercise_date).days
            if days_between > 30 or days_between < 0:
                issues.append(
                    f"Section 83(b) election must be filed within 30 days of exercise "
                    f"(election date: {section_83b_election_date}, exercise date: {exercise_date})"
                )
            holding_period_start = section_83b_election_date
    else:
        # Without 83(b) election, holding period typically starts at vesting
        # For simplicity, we'll use exercise date, but this should be vesting date
        # in a more complete implementation
        holding_period_start = exercise_date

    # Calculate holding period
    holding_period_years = years_between(holding_period_start, sale_date)
    meets_5_year_requirement = holding_period_years >= 5.0

    if not meets_5_year_requirement:
        issues.append(
            f"Stock must be held for at least 5 years "
            f"(current holding period: {holding_period_years:.2f} years)"
        )

    is_eligible = len(issues) == 0

    return QSBSEligibility(
        is_eligible=is_eligible,
        holding_period_years=holding_period_years,
        meets_5_year_requirement=meets_5_year_requirement,
        is_c_corp=is_c_corp,
        gross_assets_under_50m=gross_assets_under_50m,
        acquired_at_issuance=acquired_at_issuance,
        issues=issues,
    )


def calculate_qsbs_exclusion(
    capital_gain: float,
    basis: float,
    eligibility: QSBSEligibility,
) -> QSBSExclusionResult:
    """Calculate QSBS exclusion amounts for federal and California taxes.

    Federal QSBS exclusion:
    - 100% exclusion of capital gains
    - Limited to the greater of $10 million or 10x the original basis
    - Per issuer, per taxpayer

    California QSBS exclusion:
    - NO exclusion (California does not recognize QSBS)
    - All gains are taxed as ordinary income at California rates

    Args:
        capital_gain: Total capital gain from the sale
        basis: Original cost basis of the stock
        eligibility: QSBS eligibility information

    Returns:
        QSBSExclusionResult with exclusion amounts and warnings
    """
    if not eligibility.is_eligible:
        # No exclusion if not eligible
        return QSBSExclusionResult(
            federal_exclusion_amount=0.0,
            federal_taxable_gain=capital_gain,
            california_taxable_gain=capital_gain,
            exclusion_limit_applied="none",
            california_gap_warning=False,
        )

    # Calculate exclusion limits
    limit_10m = 10_000_000.0
    limit_10x_basis = basis * 10.0
    exclusion_limit = max(limit_10m, limit_10x_basis)

    # Determine which limit applies
    if limit_10m >= limit_10x_basis:
        limit_applied = "10m"
    else:
        limit_applied = "10x_basis"

    # Federal exclusion: 100% up to the limit
    federal_exclusion_amount = min(capital_gain, exclusion_limit)
    federal_taxable_gain = capital_gain - federal_exclusion_amount

    # California: NO exclusion - all gains are taxable
    california_taxable_gain = capital_gain

    # Warn about California gap if there's a significant exclusion
    california_gap_warning = federal_exclusion_amount > 0

    return QSBSExclusionResult(
        federal_exclusion_amount=federal_exclusion_amount,
        federal_taxable_gain=federal_taxable_gain,
        california_taxable_gain=california_taxable_gain,
        exclusion_limit_applied=limit_applied,
        california_gap_warning=california_gap_warning,
    )


def validate_83b_election_deadline(
    exercise_date: date,
    election_date: date,
) -> tuple[bool, str | None]:
    """Validate that Section 83(b) election was filed within 30 days.

    Args:
        exercise_date: Date the equity was exercised
        election_date: Date the 83(b) election was filed

    Returns:
        Tuple of (is_valid, error_message)
    """
    days_between = (election_date - exercise_date).days

    if days_between < 0:
        return (
            False,
            f"83(b) election date ({election_date}) cannot be before exercise date ({exercise_date})",
        )

    if days_between > 30:
        return False, (
            f"83(b) election must be filed within 30 days of exercise. "
            f"Exercise date: {exercise_date}, Election date: {election_date}, "
            f"Days elapsed: {days_between}"
        )

    return True, None
