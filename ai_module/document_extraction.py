
from pathlib import Path
from pypdf import PdfReader
from docx import Document


def extract_document_text(file_path):
    """
    Extract text from PDF, DOCX and DOC files.
    Returns extracted text as a string.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    extension = path.suffix.lower()

    # PDF extraction
    if extension == ".pdf":
        reader = PdfReader(str(path))
        text = "\n".join(
            page.extract_text() or ""
            for page in reader.pages
        )

    # DOCX extraction
    elif extension == ".docx":
        document = Document(str(path))
        text = "\n".join(
            paragraph.text
            for paragraph in document.paragraphs
        )

    # Old DOC format
    elif extension == ".doc":
        raise NotImplementedError(
            "Old .doc files need Microsoft Word or LibreOffice "
            "conversion before text extraction."
        )

    else:
        raise ValueError("Unsupported document format")

    text = text.strip()

    if not text:
        raise ValueError(
            "No readable text found in the document."
        )

    return text
