import pytest
from app.services.resume_parser import validate_pdf


def test_rejects_non_pdf_extension():
    with pytest.raises(ValueError):
        validate_pdf("resume.txt", "text/plain", b"%PDF-")


def test_rejects_invalid_signature():
    with pytest.raises(ValueError):
        validate_pdf("resume.pdf", "application/pdf", b"not-a-pdf")


def test_accepts_pdf_signature():
    validate_pdf("resume.pdf", "application/pdf", b"%PDF-1.7")
