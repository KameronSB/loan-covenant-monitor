import os
import unittest
from unittest.mock import patch
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, make_url, text
from sqlalchemy.orm import Session

from backend.db import engine, get_db
from backend.main import app


@unittest.skipUnless(os.getenv("RUN_CASE_DB_TESTS") == "1", "Requires test PostgreSQL")
class CaseApiTests(unittest.TestCase):
    agreement = b"%PDF-1.7\n\x00agreement bytes\n"

    @classmethod
    def setUpClass(cls):
        database_url = os.getenv("TEST_DATABASE_URL")
        if not database_url:
            raise RuntimeError("Set TEST_DATABASE_URL before running integration tests.")
        url = make_url(database_url)
        if (
            url.get_backend_name() != "postgresql"
            or url.database != "covenant_monitor_test"
        ):
            raise RuntimeError("Integration tests require covenant_monitor_test.")
        if url.database == engine.url.database:
            raise RuntimeError("Tests cannot use the application database.")

        cls.test_engine = create_engine(url, hide_parameters=True)
        cls.addClassCleanup(cls.test_engine.dispose)

    def setUp(self):
        self.connection = self.enterContext(self.test_engine.connect())
        transaction = self.connection.begin()
        self.addCleanup(transaction.rollback)
        self.assertEqual(
            self.connection.scalar(text("SELECT current_database()")),
            "covenant_monitor_test",
        )

        def override_get_db():
            # Endpoint commits release savepoints within the test's transaction.
            with Session(
                self.connection, join_transaction_mode="create_savepoint"
            ) as session:
                yield session

        self.enterContext(
            patch.dict(app.dependency_overrides, {get_db: override_get_db})
        )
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
        self.connection.execute(text("""
            ALTER TABLE case_documents ADD CONSTRAINT test_reject_upload
            CHECK (original_filename <> 'reject-upload.pdf') NOT VALID
        """))

        failed = self.upload("Rejected facility", filename="reject-upload.pdf")
        self.assertEqual(failed.status_code, 500)

        listing = self.client.get("/api/cases")
        self.assertEqual(listing.status_code, 200)
        self.assertFalse(any(row["borrower_name"] == self.borrower for row in listing.json()))

        borrower_id = self.connection.scalar(
            text("SELECT id FROM borrowers WHERE name = :name"),
            {"name": self.borrower},
        )
        self.assertIsNone(borrower_id)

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
