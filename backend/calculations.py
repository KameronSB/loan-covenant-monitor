from dataclasses import dataclass
from decimal import Decimal

from .models import QuarterRecord


@dataclass(frozen=True)
class LeverageResult:
    net_debt_usd_m: Decimal
    ratio: Decimal
    maximum: Decimal
    headroom: Decimal

    @property
    def within_maximum(self) -> bool:
        return self.headroom >= 0


def calculate_leverage(snapshot: QuarterRecord, maximum: Decimal) -> LeverageResult:
    """Calculate leverage against a maximum already selected by the caller."""
    debt = snapshot.debt_usd_m
    cash = snapshot.eligible_cash_usd_m
    ebitda = snapshot.ttm_adjusted_ebitda_usd_m

    if debt is None or cash is None or ebitda is None:
        raise ValueError("Debt, eligible cash and TTM adjusted EBITDA are required.")
    if ebitda <= 0:
        raise ValueError("TTM adjusted EBITDA must be positive.")

    net_debt = debt - cash
    ratio = net_debt / ebitda

    # Equivalent to maximum - ratio. Divide after taking the difference
    # so a rounded quotient cannot hide a small surplus or shortfall.
    headroom = (maximum * ebitda - net_debt) / ebitda

    return LeverageResult(
        net_debt_usd_m=net_debt,
        ratio=ratio,
        maximum=maximum,
        headroom=headroom,
    )