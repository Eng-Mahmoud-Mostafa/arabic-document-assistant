"""Reads uploaded files into a list of page texts."""
from __future__ import annotations

import io

from pypdf import PdfReader


class UnreadableDocument(ValueError):
    pass


def load(name: str, data: bytes) -> list[str]:
    suffix = name.lower().rsplit(".", 1)[-1]
    if suffix == "pdf":
        try:
            pages = [page.extract_text() or "" for page in PdfReader(io.BytesIO(data)).pages]
        except Exception as error:  # pypdf raises many types on damaged files
            raise UnreadableDocument("This PDF could not be read.") from error
    elif suffix == "txt":
        try:
            pages = data.decode("utf-8-sig").split("\f")  # form feed marks a new page
        except UnicodeDecodeError as error:
            raise UnreadableDocument("Save the text file as UTF-8 and try again.") from error
    else:
        raise UnreadableDocument("Upload a PDF or TXT file.")
    if not any(page.strip() for page in pages):
        raise UnreadableDocument("No text found. Scanned PDFs need OCR first.")
    return pages
