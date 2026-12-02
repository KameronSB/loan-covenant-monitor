import unittest
from dataclasses import replace
from datetime import date
from decimal import Decimal

from backend.assessment import assess_quarter, select_base_rule
from backend.data import load_data


class AssessmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load_data()

    def test_all_eight_quarters(self):
        # Quarter, status, base maximum, signed headroom, review reason fragment.
        cases = [
            ("2024-09-27", "within_limit", "4.75", "0", ""),
            ("2025-01-03", "within_limit", "4.75", "0.25", ""),
            ("2025-04-04", "above_limit", "4.25", "-0.25", ""),
            ("2025-07-04", "within_limit", "4.00", "0.10", ""),
            ("2025-10-03", "above_limit", "4.00", "-0.0001", ""),
            ("2026-01-02", "needs_review", "4.00", None, "EBITDA"),
            ("2026-04-03", "needs_review", "4.00", None, "election"),
            ("2026-07-03", "needs_review", "4.00", None, "evidence"),
        ]

        self.assertEqual(len(cases), len(self.data.snapshots_by_quarter))

        for iso_day, status, maximum, headroom, reason in cases:
            with self.subTest(quarter=iso_day):
                day = date.fromisoformat(iso_day)
                assessment = assess_quarter(self.data, day)

                self.assertEqual(assessment.status, status)
                self.assertEqual(assessment.base_rule.maximum, Decimal(maximum))

                if headroom is None:
                    self.assertIsNone(assessment.calculation)
                    self.assertIn(reason, assessment.reason)
                else:
                    self.assertEqual(
                        assessment.calculation.headroom,
                        Decimal(headroom),
                    )

    def test_named_quarter_rule_does_not_carry_forward(self):
        # January's "on" rule cannot be reused for a date in March.
        with self.assertRaisesRegex(ValueError, "No reviewed"):
            select_base_rule(self.data.terms, date(2025, 3, 31))

    def test_historical_window(self):
        terms = self.data.terms
        endpoint = date(2024, 6, 30)
        earlier = date(2024, 3, 31)

        self.assertEqual(select_base_rule(terms, endpoint).locator, "§7.01(i)")

        with self.assertRaisesRegex(ValueError, "No reviewed"):
            select_base_rule(terms, earlier)

        # Hypothetical closing date used only for this boundary test.
        rule = select_base_rule(terms, earlier, closing_date=date(2024, 1, 1))
        self.assertEqual(rule.locator, "§7.01(i)")

        # "After closing" excludes the closing date itself.
        with self.assertRaisesRegex(ValueError, "No reviewed"):
            select_base_rule(terms, earlier, closing_date=earlier)

    def test_conflicting_evidence_needs_review(self):
        day = date(2025, 1, 3)
        snapshot = self.data.snapshots_by_quarter[day]

        # The submission says 510. The supporting row now says 511.
        pack = self.data.pack_by_id.copy()
        pack[snapshot.evidence_id] = snapshot.model_copy(
            update={"debt_usd_m": Decimal("511")}
        )
        data = replace(self.data, pack_by_id=pack)

        assessment = assess_quarter(data, day)

        self.assertEqual(assessment.status, "needs_review")
        self.assertIn("disagree", assessment.reason)
        self.assertIsNone(assessment.calculation)

    def test_unknown_election_needs_review_even_when_records_agree(self):
        day = date(2025, 1, 3)
        row = self.data.snapshots_by_quarter[day].model_copy(
            update={"acquisition_election": "unknown"}
        )
        data = replace(
            self.data,
            snapshots_by_quarter={day: row},
            pack_by_id={row.evidence_id: row},
        )

        assessment = assess_quarter(data, day)

        self.assertEqual(assessment.status, "needs_review")
        self.assertIn("election", assessment.reason)
        self.assertIsNone(assessment.calculation)

    def test_ambiguous_or_unevidenced_rule_needs_review(self):
        day = date(2025, 1, 3)
        original = self.data.terms.limits[day]

        overlapping_rule = original.model_copy(update={"scope": "from"})
        missing_source = original.model_copy(update={"source_phrase": ""})

        cases = [
            ({date(2024, 12, 31): overlapping_rule}, "Multiple"),
            ({day: missing_source}, "source evidence"),
        ]

        for changes, reason in cases:
            with self.subTest(reason=reason):
                limits = self.data.terms.limits | changes
                terms = self.data.terms.model_copy(update={"limits": limits})
                assessment = assess_quarter(replace(self.data, terms=terms), day)

                self.assertEqual(assessment.status, "needs_review")
                self.assertIn(reason, assessment.reason)
                self.assertIsNone(assessment.calculation)

    def test_unknown_snapshot_is_a_lookup_error(self):
        with self.assertRaises(KeyError):
            assess_quarter(self.data, date(2030, 1, 1))