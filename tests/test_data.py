import unittest
from datetime import date
from decimal import Decimal

from backend.data import load_data


class DataLoadingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load_data()

    def test_fixture_counts(self):
        self.assertEqual(len(self.data.snapshots_by_quarter), 8)
        self.assertEqual(len(self.data.terms.limits), 5)
        self.assertEqual(len(self.data.pack_by_id), 7)

    def test_january_snapshot_matches_its_evidence(self):
        snapshot = self.data.snapshots_by_quarter[date(2025, 1, 3)]
        self.assertEqual(snapshot.borrower, "Alder Ridge Components")
        self.assertEqual(snapshot.evidence_id, "ARC-2025-01-03")
        self.assertIsInstance(snapshot.debt_usd_m, Decimal)
        self.assertEqual(snapshot.debt_usd_m, Decimal("510.00"))
        self.assertEqual(snapshot.eligible_cash_usd_m, Decimal("60.00"))
        self.assertEqual(snapshot.ttm_adjusted_ebitda_usd_m, Decimal("100.00"))
        self.assertEqual(self.data.evidence_for(snapshot), snapshot)

    def test_rule_preserves_date_scope_and_source(self):
        rule = self.data.terms.limits[date(2025, 7, 4)]
        self.assertIsInstance(rule.maximum, Decimal)
        self.assertEqual(rule.maximum, Decimal("4.00"))
        self.assertEqual(rule.scope, "from")
        self.assertEqual(rule.locator, "§7.01(v)")
        self.assertEqual(rule.source_phrase, "July 4, 2025")

    def test_missing_ebitda_stays_missing_in_both_formats(self):
        snapshot = self.data.snapshots_by_quarter[date(2026, 1, 2)]
        evidence = self.data.evidence_for(snapshot)
        self.assertIsNotNone(evidence)
        self.assertIsNone(snapshot.ttm_adjusted_ebitda_usd_m)
        self.assertIsNone(evidence.ttm_adjusted_ebitda_usd_m)

    def test_july_2026_snapshot_has_no_supporting_row(self):
        snapshot = self.data.snapshots_by_quarter[date(2026, 7, 3)]
        self.assertEqual(snapshot.evidence_id, "ARC-2026-07-03")
        self.assertIsNone(self.data.evidence_for(snapshot))