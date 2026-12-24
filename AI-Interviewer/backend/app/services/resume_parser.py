from pathlib import Path
import fitz


def validate_pdf(filename: str, content_type: str | None, data: bytes) -> None:
    if not filename.lower().endswith(".pdf"):
        raise ValueError("Only PDF files are accepted")
    if content_type not in (None, "application/pdf", "application/x-pdf"):
        raise ValueError("The upload is not a PDF")
    if not data.startswith(b"%PDF-"):
        raise ValueError("Invalid PDF signature")


def extract_pdf_text(path: Path) -> str:
    parts = []
    with fitz.open(path) as document:
        for page in document:
            parts.append(page.get_text("text"))
    text = "\n".join(parts).strip()
    if len(text) < 40:
        raise ValueError("This PDF appears to be scanned or has too little readable text.")
    return text[:50000]
