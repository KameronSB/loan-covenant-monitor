from typing import Annotated
from urllib.parse import quote

from fastapi import APIRouter, Depends, File, Form, HTTPException, Response, UploadFile
from sqlalchemy import text
from sqlalchemy.orm import Session

from backend.db import get_db

router = APIRouter(prefix="/api/cases", tags=["cases"])
DbSession = Annotated[Session, Depends(get_db)]
MAX_AGREEMENT_BYTES = 10 * 1024 * 1024
MAX_NAME_LENGTH = 255

ALLOWED_MEDIA_TYPES = {
    "application/pdf",
    "application/octet-stream",
}

CASE_SELECT = """
    SELECT c.id AS case_id, c.name AS case_name, b.name AS borrower_name
    FROM loan_cases AS c
    JOIN borrowers AS b ON b.id = c.borrower_id
"""


@router.post("", status_code=201)
def create_case(
    db: DbSession,
    borrower_name: Annotated[str, Form()],
    case_name: Annotated[str, Form()],
    agreement: Annotated[UploadFile, File()],
) -> dict[str, int]:
    borrower_name = borrower_name.strip()
    case_name = case_name.strip()

    filename = (
        (agreement.filename or "")
        .replace("\\", "/")
        .rsplit("/", 1)[-1]
    )

    media_type = (
        agreement.content_type or "application/octet-stream"
    ).lower()

    if not borrower_name or not case_name:
        raise HTTPException(
            422,
            "Borrower and case names are required.",
        )

    if filename.strip() in {"", ".", ".."}:
        raise HTTPException(
            422,
            "An agreement filename is required.",
        )

    names = (borrower_name, case_name, filename)

    if any(len(value) > MAX_NAME_LENGTH for value in names):
        raise HTTPException(
            422,
            "Names and filenames cannot exceed 255 characters.",
        )

    if any(not value.isprintable() for value in names):
        raise HTTPException(
            422,
            "Upload metadata contains invalid characters.",
        )

    content = agreement.file.read(MAX_AGREEMENT_BYTES + 1)

    if not content:
        raise HTTPException(
            422,
            "The agreement file is empty.",
        )

    if len(content) > MAX_AGREEMENT_BYTES:
        raise HTTPException(
            413,
            "The agreement exceeds 10 MiB.",
        )

    if (
        not filename.lower().endswith(".pdf")
        or media_type not in ALLOWED_MEDIA_TYPES
        or not content.startswith(b"%PDF-")
    ):
        raise HTTPException(
            415,
            "Please upload a PDF agreement.",
        )

    media_type = "application/pdf"

    with db.begin():
        borrower_id = db.execute(
            text("""
                INSERT INTO borrowers (name) VALUES (:name)
                ON CONFLICT (name) DO NOTHING
                RETURNING id
            """),
            {"name": borrower_name},
        ).scalar_one_or_none()

        if borrower_id is None:
            borrower_id = db.execute(
                text("SELECT id FROM borrowers WHERE name = :name"),
                {"name": borrower_name},
            ).scalar_one()

        case_id = db.execute(
            text("""
                INSERT INTO loan_cases (borrower_id, name)
                VALUES (:borrower_id, :name)
                RETURNING id
            """),
            {"borrower_id": borrower_id, "name": case_name},
        ).scalar_one()

        document_id = db.execute(
            text("""
                INSERT INTO case_documents
                    (case_id, original_filename, media_type, content)
                VALUES (:case_id, :filename, :media_type, :content)
                RETURNING id
            """),
            {
                "case_id": case_id,
                "filename": filename,
                "media_type": media_type,
                "content": content,
            },
        ).scalar_one()

    return {"borrower_id": borrower_id, "case_id": case_id, "document_id": document_id}


@router.get("")
def list_cases(db: DbSession):
    cases = db.execute(text(CASE_SELECT + " ORDER BY c.id DESC")).mappings()
    return [dict(case) for case in cases]


@router.get("/{case_id}")
def get_case(case_id: int, db: DbSession):
    case = db.execute(
        text(CASE_SELECT + " WHERE c.id = :case_id"),
        {"case_id": case_id},
    ).mappings().one_or_none()
    if case is None:
        raise HTTPException(404, "Case not found.")

    documents = db.execute(
        text("""
            SELECT id AS document_id, original_filename, media_type, uploaded_at
            FROM case_documents
            WHERE case_id = :case_id
            ORDER BY id
        """),
        {"case_id": case_id},
    ).mappings()

    return {**case, "documents": [dict(document) for document in documents]}


@router.get("/{case_id}/documents/{document_id}/download", response_class=Response)
def download_document(case_id: int, document_id: int, db: DbSession):
    document = db.execute(
        text("""
            SELECT original_filename, content
            FROM case_documents
            WHERE case_id = :case_id AND id = :document_id
        """),
        {"case_id": case_id, "document_id": document_id},
    ).mappings().one_or_none()
    if document is None:
        raise HTTPException(404, "Document not found.")

    filename = quote(document["original_filename"], safe="")
    return Response(
        content=bytes(document["content"]),
        media_type="application/octet-stream",
        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{filename}"},
    )