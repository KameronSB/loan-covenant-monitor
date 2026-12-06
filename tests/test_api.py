import unittest

from fastapi.testclient import TestClient

from backend.main import app


class SnapshotApiTests(unittest.TestCase):
    def setUp(self):
        self.client = self.enterContext(TestClient(app))

    def test_quarters_are_sorted_iso_dates(self):
        response = self.client.get("/api/quarters")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [
            "2024-09-27", "2025-01-03", "2025-04-04", "2025-07-04",
            "2025-10-03", "2026-01-02", "2026-04-03", "2026-07-03",
        ])

    def test_same_finances_different_limits(self):
        cases = [
            ("2025-01-03", "within_limit", "4.75", "0.25", "§7.01(iii)"),
            ("2025-04-04", "above_limit", "4.25", "-0.25", "§7.01(iv)"),
        ]

        for day, status, maximum, headroom, clause in cases:
            with self.subTest(quarter=day):
                response = self.client.get("/api/snapshots", params={"quarter": day})
                self.assertEqual(response.status_code, 200)

                body = response.json()
                row = body["assessment"]

                self.assertEqual(row["snapshot"]["quarter_end"], day)
                self.assertEqual(row["snapshot"]["debt_usd_m"], "510.00")
                self.assertEqual(row["status"], status)
                self.assertEqual(row["calculation"]["ratio"], "4.5")
                self.assertEqual(row["calculation"]["maximum"], maximum)
                self.assertEqual(row["calculation"]["headroom"], headroom)
                self.assertEqual(row["base_rule"]["locator"], clause)
                self.assertIn("§7.01", body["section"])
                self.assertTrue(body["source_url"].startswith("https://www.sec.gov/"))
                self.assertIn("Third Amendment", body["source_title"])

    def test_small_shortfall_survives_json_serialization(self):
        response = self.client.get("/api/snapshots", params={"quarter": "2025-10-03"})

        self.assertEqual(response.status_code, 200)
        row = response.json()["assessment"]
        self.assertEqual(row["status"], "above_limit")
        self.assertEqual(row["calculation"]["headroom"], "-0.0001")

    def test_review_cases_return_a_reason(self):
        cases = [
            ("2026-01-02", "EBITDA"),
            ("2026-04-03", "election"),
            ("2026-07-03", "evidence"),
        ]

        for day, reason in cases:
            with self.subTest(quarter=day):
                response = self.client.get("/api/snapshots", params={"quarter": day})
                self.assertEqual(response.status_code, 200)

                row = response.json()["assessment"]
                self.assertEqual(row["status"], "needs_review")
                self.assertIn(reason, row["reason"])
                self.assertEqual(row["base_rule"]["maximum"], "4.00")
                self.assertIsNone(row["calculation"])

    def test_unknown_quarter_returns_404(self):
        response = self.client.get("/api/snapshots", params={"quarter": "2030-01-01"})
        self.assertEqual(response.status_code, 404)

    def test_missing_or_invalid_quarter_returns_422(self):
        for params in ({}, {"quarter": "banana"}):
            with self.subTest(params=params):
                response = self.client.get("/api/snapshots", params=params)
                self.assertEqual(response.status_code, 422)