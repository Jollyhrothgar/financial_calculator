"""Data models for scenarios."""

from dataclasses import dataclass
from datetime import date
from typing import Literal, Optional


FilingStatus = Literal["Single", "MarriedFilingJointly", "HeadOfHousehold"]
EquityType = Literal["ISO", "NSO", "RSU"]
VestingFrequency = Literal["monthly", "quarterly", "annual"]


@dataclass
class EquityGrant:
    """Represents an equity grant."""

    equity_type: EquityType
    grant_date: date
    shares_granted: int
    strike_price: float  # For ISOs/NSOs only
    fmv_at_grant: float


@dataclass
class VestingSchedule:
    """Represents a vesting schedule."""

    start_date: date
    period_years: int
    cliff_years: int
    frequency: VestingFrequency


@dataclass
class ExerciseScenario:
    """Represents an exercise and sale scenario."""

    exercise_date: date
    shares_to_exercise: int
    sale_date: date
    shares_to_sell: int
    fmv_at_exercise: Optional[float] = None
    fmv_at_sale: Optional[float] = None


@dataclass
class PersonalInfo:
    """Represents personal financial information."""

    annual_income: float
    filing_status: FilingStatus
    deductions: float
    salt_deduction: Optional[float] = None
    state: str = "CA"


@dataclass
class Scenario:
    """Complete scenario for calculation."""

    equity: EquityGrant
    vesting: VestingSchedule
    exercise: ExerciseScenario
    personal: PersonalInfo


@dataclass
class QSBSInfo:
    """QSBS eligibility information."""

    is_c_corp: bool = False
    gross_assets_under_50m: bool = False
    acquired_at_issuance: bool = False
    section_83b_election: bool = False
    section_83b_election_date: Optional[date] = None


@dataclass
class ISOOptions:
    """ISO-specific options."""

    disposition_type: Literal["qualifying", "disqualifying"] = "qualifying"
