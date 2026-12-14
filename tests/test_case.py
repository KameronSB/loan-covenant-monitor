import os
import unittest
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import text

from backend.db import engine
from backend.main import app


@unittest.skipUnless(os.getenv("RUN_CASE_DB_TESTS") == "1", "Requires test PostgreSQL")
class CaseApiTests(unittest.TestCase):
    agreement = b"%PDF-1.7\n\x00agreement bytes\n"

    def setUp(self):
        self.client = self.enterContext(TestClient(app, raise_server_exceptions=False))
        self.borrower = f"Test borrower {uuid4()}"

    def upload(self, case_name, filename="Loan agreement.pdf"):
        return self.client.post(
            "/api/cases",
            data={"borrower_name": self.borrower, "case_name": case_name},
            files={"agreement": (filename, self.agreement, "application/pdf")},
        )

    def test_create_list_reopen_and_download(self):
        created = self.upload("2025 revolving facility")
        self.assertEqual(created.status_code, 201, created.text)
        case_id = created.json()["case_id"]
        document_id = created.json()["document_id"]

        listing = self.client.get("/api/cases")
        self.assertEqual(listing.status_code, 200)
        self.assertIn(
            {
                "case_id": case_id,
                "case_name": "2025 revolving facility",
                "borrower_name": self.borrower,
            },
            listing.json(),
        )

        detail = self.client.get(f"/api/cases/{case_id}")
        self.assertEqual(detail.status_code, 200)
        document = detail.json()["documents"][0]
        self.assertEqual(document["document_id"], document_id)
        self.assertEqual(document["original_filename"], "Loan agreement.pdf")

        download = self.client.get(
            f"/api/cases/{case_id}/documents/{document_id}/download"
        )
        self.assertEqual(download.status_code, 200)
        self.assertEqual(download.content, self.agreement)
        self.assertEqual(
            download.headers["content-disposition"],
            "attachment; filename*=UTF-8''Loan%20agreement.pdf",
        )

    def test_failed_document_insert_rolls_back_case_and_borrower(self):
        with engine.begin() as connection:
            connection.execute(text("""
                ALTER TABLE case_documents ADD CONSTRAINT test_reject_upload
                CHECK (original_filename <> 'reject-upload.pdf') NOT VALID
            """))
        self.addCleanup(self.drop_rejection_constraint)

        failed = self.upload("Rejected facility", filename="reject-upload.pdf")
        self.assertEqual(failed.status_code, 500)

        listing = self.client.get("/api/cases")
        self.assertEqual(listing.status_code, 200)
        self.assertFalse(any(row["borrower_name"] == self.borrower for row in listing.json()))

        with engine.connect() as connection:
            borrower_id = connection.execute(
                text("SELECT id FROM borrowers WHERE name = :name"),
                {"name": self.borrower},
            ).scalar_one_or_none()
        self.assertIsNone(borrower_id)

    def drop_rejection_constraint(self):
        with engine.begin() as connection:
            connection.execute(text("""
                ALTER TABLE case_documents DROP CONSTRAINT test_reject_upload
            """))

    def test_document_under_another_case_returns_404(self):
        first = self.upload("Facility A")
        second = self.upload("Facility B")
        self.assertEqual(first.status_code, 201, first.text)
        self.assertEqual(second.status_code, 201, second.text)
        self.assertEqual(first.json()["borrower_id"], second.json()["borrower_id"])

        case_id = second.json()["case_id"]
        document_id = first.json()["document_id"]
        response = self.client.get(
            f"/api/cases/{case_id}/documents/{document_id}/download"
        )
        self.assertEqual(response.status_code, 404)