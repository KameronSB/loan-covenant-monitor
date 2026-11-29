import unittest
from datetime import date
from decimal import Decimal

from backend.calculations import calculate_leverage
from backend.data import load_data


class LeverageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load_data()

    def test_same_finances_different_limits(self):
        cases = [
            (date(2025, 1, 3), Decimal("0.25"), True),
            (date(2025, 4, 4), Decimal("-0.25"), False),
        ]
        for day, expected_headroom, expected_within in cases:
            with self.subTest(day=day):
                snapshot = self.data.snapshots_by_quarter[day]
                maximum = self.data.terms.limits[day].maximum
                result = calculate_leverage(snapshot, maximum)

                self.assertIsInstance(result.ratio, Decimal)
                self.assertIsInstance(result.headroom, Decimal)
                self.assertEqual(result.net_debt_usd_m, Decimal("450.00"))
                self.assertEqual(result.ratio, Decimal("4.50"))
                self.assertEqual(result.headroom, expected_headroom)
                self.assertEqual(result.within_maximum, expected_within)

    def test_equality_is_within_maximum(self):
        day = date(2024, 9, 27)
        snapshot = self.data.snapshots_by_quarter[day]
        result = calculate_leverage(snapshot, self.data.terms.limits[day].maximum)

        self.assertEqual(result.ratio, Decimal("4.75"))
        self.assertEqual(result.headroom, Decimal("0"))
        self.assertTrue(result.within_maximum)

    def test_october_shortfall_survives_display_rounding(self):
        snapshot = self.data.snapshots_by_quarter[date(2025, 10, 3)]
        july_rule = self.data.terms.limits[date(2025, 7, 4)]
        result = calculate_leverage(snapshot, july_rule.maximum)

        self.assertEqual(result.ratio, Decimal("4.0001"))
        self.assertEqual(result.headroom, Decimal("-0.0001"))
        self.assertFalse(result.within_maximum)

    def test_missing_financial_inputs(self):
        day = date(2025, 1, 3)
        snapshot = self.data.snapshots_by_quarter[day]
        maximum = self.data.terms.limits[day].maximum
        for field in ("debt_usd_m", "eligible_cash_usd_m", "ttm_adjusted_ebitda_usd_m"):
            with self.subTest(field=field):
                incomplete = snapshot.model_copy(update={field: None})
                with self.assertRaisesRegex(ValueError, "required"):
                    calculate_leverage(incomplete, maximum)

    def test_zero_or_negative_ebitda(self):
        day = date(2025, 1, 3)
        snapshot = self.data.snapshots_by_quarter[day]
        maximum = self.data.terms.limits[day].maximum
        for earnings in (Decimal("0"), Decimal("-1")):
            with self.subTest(earnings=earnings):
                changed = snapshot.model_copy(update={"ttm_adjusted_ebitda_usd_m": earnings})
                with self.assertRaisesRegex(ValueError, "positive"):
                    calculate_leverage(changed, maximum)