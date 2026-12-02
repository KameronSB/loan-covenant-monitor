from dataclasses import dataclass
from datetime import date
from typing import Literal

from .calculations import LeverageResult, calculate_leverage
from .data import CovenantData
from .models import CovenantTerms, LimitRule, QuarterRecord


@dataclass(frozen=True)
class Assessment:
    snapshot: QuarterRecord
    status: Literal["within_limit", "above_limit", "needs_review"]
    reason: str
    base_rule: LimitRule | None = None
    calculation: LeverageResult | None = None


def select_base_rule(
    terms: CovenantTerms,
    quarter_end: date,
    *,
    closing_date: date | None = None,
) -> LimitRule:
    """Select one reviewed rule for a known fiscal quarter end."""
    matches: list[LimitRule] = []

    for anchor, rule in terms.limits.items():
        if rule.scope == "on":
            applies = quarter_end == anchor
        elif rule.scope == "from":
            applies = quarter_end >= anchor
        else:  # after_closing_through
            # The clause explicitly names the end date. Applying this rule
            # to an earlier quarter requires a verified closing date.
            if closing_date is None:
                applies = quarter_end == anchor
            else:
                applies = closing_date < quarter_end <= anchor

        if applies:
            matches.append(rule)

    if not matches:
        raise ValueError("No reviewed base rule covers this fiscal quarter.")
    if len(matches) > 1:
        raise ValueError("Multiple reviewed base rules cover this fiscal quarter.")

    rule = matches[0]
    if not rule.locator.strip() or not rule.source_phrase.strip():
        raise ValueError("The base rule is missing its source evidence.")

    return rule


def assess_quarter(
    data: CovenantData,
    quarter_end: date,
    *,
    closing_date: date | None = None,
) -> Assessment:
    """Assess a submitted quarter. An unknown quarter raises KeyError."""
    snapshot = data.snapshots_by_quarter[quarter_end]

    try:
        rule = select_base_rule(data.terms, quarter_end, closing_date=closing_date)
    except ValueError as error:
        return Assessment(snapshot, "needs_review", str(error))

    evidence = data.evidence_for(snapshot)

    if evidence is None:
        return Assessment(
            snapshot,
            "needs_review",
            "Borrower-pack evidence is missing.",
            base_rule=rule,
        )

    if evidence != snapshot:
        return Assessment(
            snapshot,
            "needs_review",
            "Snapshot and borrower-pack evidence disagree.",
            base_rule=rule,
        )

    if snapshot.acquisition_election != "inactive":
        return Assessment(
            snapshot,
            "needs_review",
            "Verify the acquisition election and its supporting evidence.",
            base_rule=rule,
        )

    try:
        result = calculate_leverage(snapshot, rule.maximum)
    except ValueError as error:
        inputs = {
            "debt": snapshot.debt_usd_m,
            "eligible cash": snapshot.eligible_cash_usd_m,
            "TTM adjusted EBITDA": snapshot.ttm_adjusted_ebitda_usd_m,
        }
        missing = [name for name, value in inputs.items() if value is None]
        if missing:
            reason = f"Missing financial input: {', '.join(missing)}."
        else:
            reason = str(error)
        return Assessment(snapshot, "needs_review", reason, base_rule=rule)

    if result.within_maximum:
        return Assessment(
            snapshot,
            "within_limit",
            "Leverage is at or below the applicable maximum.",
            base_rule=rule,
            calculation=result,
        )

    return Assessment(
        snapshot,
        "above_limit",
        "Leverage exceeds the applicable maximum.",
        base_rule=rule,
        calculation=result,
    )