import unittest
from datetime import datetime, timezone
from unittest.mock import MagicMock, Mock, patch

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from backend.case import MAX_AGREEMENT_BYTES
from backend.db import get_db
from backend.main import app


class CaseEndpointTests(unittest.TestCase):
    agreement = b"%PDF-1.7\nagreement bytes\n"
    case = {"case_id": 2, "case_name": "Facility A", "borrower_name": "Acme"}

    def setUp(self):
        self.db = MagicMock(spec=Session)
        self.enterContext(
            patch.dict(app.dependency_overrides, {get_db: lambda: self.db})
        )
        self.client = self.enterContext(TestClient(app))

    def upload(
        self,
        borrower_name="Acme",
        case_name="Facility A",
        filename="Loan agreement.pdf",
        content=agreement,
    ):
        return self.client.post(
            "/api/cases",
            data={"borrower_name": borrower_name, "case_name": case_name},
            files={"agreement": (filename, content, "application/pdf")},
        )

    def test_create_case(self):
        self.db.execute.return_value.scalar_one_or_none.return_value = 1
        self.db.execute.return_value.scalar_one.side_effect = [2, 3]

        response = self.upload(
            borrower_name=" Acme ", filename="folder/Loan agreement.pdf"
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(
            response.json(), {"borrower_id": 1, "case_id": 2, "document_id": 3}
        )
        self.assertEqual(
            [call.args[1] for call in self.db.execute.call_args_list],
            [
                {"name": "Acme"},
                {"borrower_id": 1, "name": "Facility A"},
                {
                    "case_id": 2,
                    "filename": "Loan agreement.pdf",
                    "media_type": "application/pdf",
                    "content": self.agreement,
                },
            ],
        )

    def test_list_cases(self):
        self.db.execute.return_value.mappings.return_value = [self.case]

        response = self.client.get("/api/cases")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [self.case])

    def test_get_case(self):
        document = {
            "document_id": 3,
            "original_filename": "Loan agreement.pdf",
            "media_type": "application/pdf",
            "uploaded_at": datetime(2026, 1, 1, tzinfo=timezone.utc),
        }
        case_result = Mock()
        case_result.mappings.return_value.one_or_none.return_value = self.case
        document_result = Mock()
        document_result.mappings.return_value = [document]
        self.db.execute.side_effect = [case_result, document_result]

        response = self.client.get("/api/cases/2")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {
                **self.case,
                "documents": [{**document, "uploaded_at": "2026-01-01T00:00:00+00:00"}],
            },
        )

    def test_download_document(self):
        rows = self.db.execute.return_value.mappings.return_value
        rows.one_or_none.return_value = {
            "original_filename": "Loan agreement.pdf",
            "content": self.agreement,
        }

        response = self.client.get("/api/cases/2/documents/3/download")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content, self.agreement)
        self.assertEqual(
            response.headers["content-disposition"],
            "attachment; filename*=UTF-8''Loan%20agreement.pdf",
        )
        self.assertEqual(response.headers["content-type"], "application/octet-stream")

    def test_missing_case_or_document(self):
        rows = self.db.execute.return_value.mappings.return_value
        rows.one_or_none.return_value = None

        for path, detail in (
            ("/api/cases/42", "Case not found."),
            ("/api/cases/2/documents/42/download", "Document not found."),
        ):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 404)
                self.assertEqual(response.json(), {"detail": detail})

    def test_invalid_uploads(self):
        for fields, status in (
            ({"borrower_name": " "}, 422),
            ({"case_name": " "}, 422),
            ({"filename": ".."}, 422),
            ({"borrower_name": "Acme\x00"}, 422),
            ({"content": b""}, 422),
            ({"content": b"x" * (MAX_AGREEMENT_BYTES + 1)}, 413),
        ):
            with self.subTest(fields=list(fields), status=status):
                response = self.upload(**fields)
                self.assertEqual(response.status_code, status)

        self.db.begin.assert_not_called()
        self.db.execute.assert_not_called()
