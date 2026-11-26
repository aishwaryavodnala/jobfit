"""Turn uploaded files and pasted text into clean plain text."""

import io
import re

from pypdf import PdfReader


def pdf_to_text(file_bytes: bytes) -> str:
    """Extract the text of every page of a PDF."""
    reader = PdfReader(io.BytesIO(file_bytes))
    pages = [page.extract_text() or "" for page in reader.pages]
    return clean_text("\n".join(pages))


def clean_text(text: str) -> str:
    """Normalise bullets and whitespace so later regexes behave."""
    text = text.replace("•", "\n- ").replace("●", "\n- ").replace("", "\n- ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n\s*\n+", "\n", text)
    return text.strip()


def split_lines(text: str) -> list[str]:
    """Non-empty, stripped lines of text."""
    return [line.strip(" -*\t") for line in text.splitlines() if line.strip(" -*\t")]
