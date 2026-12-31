"""Robust PDF and text resume ingestion with graceful edge-case handling."""

from __future__ import annotations

import io
from dataclasses import dataclass, field
from typing import List, Optional

import pdfplumber
from pypdf import PdfReader
from pypdf.errors import PdfReadError


@dataclass
class ParsedDocument:
    text: str
    source_type: str  # "pdf" | "text"
    page_count: int = 1
    char_count: int = 0
    word_count: int = 0
    warnings: List[str] = field(default_factory=list)
    error: Optional[str] = None
    is_scanned_likely: bool = False
    detected_sections: List[str] = field(default_factory=list)


SECTION_KEYWORDS = {
    "Experience": ["experience", "work history", "employment", "career"],
    "Skills": ["skills", "technical skills", "technologies", "tech stack", "competencies"],
    "Projects": ["projects", "key projects", "personal projects", "open source"],
    "Education": ["education", "academic", "degree", "university", "b.tech", "b.s.", "m.s."],
    "Certifications": ["certifications", "certificates", "awards"],
}


def detect_sections(text: str) -> List[str]:
    lower = text.lower()
    found: List[str] = []
    for section, keywords in SECTION_KEYWORDS.items():
        for kw in keywords:
            if kw in lower:
                found.append(section)
                break
    return found


def parse_text_resume(raw_text: str, filename: Optional[str] = None) -> ParsedDocument:
    cleaned = (raw_text or "").strip()
    if not cleaned:
        return ParsedDocument(
            text="",
            source_type="text",
            page_count=0,
            error="The resume text is empty. Please paste resume content or upload a valid PDF/TXT file.",
        )

    words = cleaned.split()
    warnings: List[str] = []
    if len(words) < 25:
        warnings.append(
            f"Resume text is very short ({len(words)} words). Match accuracy may be limited."
        )

    return ParsedDocument(
        text=cleaned,
        source_type="text",
        page_count=1,
        char_count=len(cleaned),
        word_count=len(words),
        warnings=warnings,
        detected_sections=detect_sections(cleaned),
    )


def parse_pdf_bytes(data: bytes, filename: str = "resume.pdf") -> ParsedDocument:
    if not data or len(data) == 0:
        return ParsedDocument(
            text="",
            source_type="pdf",
            page_count=0,
            error=f"Uploaded file '{filename}' is empty (0 bytes).",
        )

    # Check PDF magic header (allow leading whitespace/BOM just in case)
    header_slice = data[:1024].lstrip()
    if not header_slice.startswith(b"%PDF-"):
        return ParsedDocument(
            text="",
            source_type="pdf",
            page_count=0,
            error=(
                f"'{filename}' does not appear to be a valid PDF file (missing %PDF header). "
                "Please upload a real PDF or a .txt/.md file."
            ),
        )

    warnings: List[str] = []
    page_texts: List[str] = []
    page_count = 0

    # Primary pass with pypdf
    try:
        reader = PdfReader(io.BytesIO(data), strict=False)
        if reader.is_encrypted:
            try:
                decrypt_res = reader.decrypt("")
                if decrypt_res == 0:
                    return ParsedDocument(
                        text="",
                        source_type="pdf",
                        page_count=len(reader.pages),
                        error=f"'{filename}' is password-protected/encrypted and cannot be read.",
                    )
            except Exception:
                return ParsedDocument(
                    text="",
                    source_type="pdf",
                    page_count=0,
                    error=f"'{filename}' is encrypted and could not be unlocked.",
                )

        page_count = len(reader.pages)
        if page_count == 0:
            return ParsedDocument(
                text="",
                source_type="pdf",
                page_count=0,
                error=f"'{filename}' contains 0 pages.",
            )

        for page in reader.pages:
            extracted = page.extract_text() or ""
            page_texts.append(extracted.strip())

    except PdfReadError as exc:
        return ParsedDocument(
            text="",
            source_type="pdf",
            page_count=0,
            error=f"Malformed or corrupted PDF ('{filename}'): {exc}",
        )
    except Exception as exc:
        return ParsedDocument(
            text="",
            source_type="pdf",
            page_count=0,
            error=f"Failed to parse PDF '{filename}': {exc}",
        )

    combined = "\n\n".join(t for t in page_texts if t).strip()

    # Fallback pass with pdfplumber if pypdf yielded very little text
    if len(combined) < 40:
        try:
            plumber_texts: List[str] = []
            with pdfplumber.open(io.BytesIO(data)) as pdf:
                page_count = len(pdf.pages)
                for page in pdf.pages:
                    t = page.extract_text() or ""
                    if t.strip():
                        plumber_texts.append(t.strip())
            plumber_combined = "\n\n".join(plumber_texts).strip()
            if len(plumber_combined) > len(combined):
                combined = plumber_combined
        except Exception:
            # Keep whatever pypdf extracted; don't crash on fallback
            pass

    if not combined:
        return ParsedDocument(
            text="",
            source_type="pdf",
            page_count=page_count,
            char_count=0,
            word_count=0,
            is_scanned_likely=True,
            error=(
                f"No extractable text found in '{filename}' ({page_count} page(s)). "
                "This looks like a scanned or image-only PDF. Please run OCR or paste the resume text directly."
            ),
        )

    words = combined.split()
    avg_chars_per_page = len(combined) / max(page_count, 1)
    is_scanned_likely = avg_chars_per_page < 120 and page_count >= 1
    if is_scanned_likely:
        warnings.append(
            f"Low text density ({int(avg_chars_per_page)} chars/page). "
            "Some pages may be scanned images or graphics."
        )
    elif len(words) < 30:
        warnings.append(
            f"Extracted resume text is unusually short ({len(words)} words)."
        )

    return ParsedDocument(
        text=combined,
        source_type="pdf",
        page_count=page_count,
        char_count=len(combined),
        word_count=len(words),
        warnings=warnings,
        is_scanned_likely=is_scanned_likely,
        detected_sections=detect_sections(combined),
    )


def parse_uploaded_file(filename: str, data: bytes) -> ParsedDocument:
    lower = (filename or "").lower()
    if lower.endswith(".pdf"):
        return parse_pdf_bytes(data, filename=filename)

    if lower.endswith((".txt", ".md", ".text")):
        if not data:
            return ParsedDocument(
                text="",
                source_type="text",
                page_count=0,
                error=f"Uploaded file '{filename}' is empty (0 bytes).",
            )
        try:
            decoded = data.decode("utf-8")
        except UnicodeDecodeError:
            decoded = data.decode("latin-1", errors="replace")
        return parse_text_resume(decoded, filename=filename)

    return ParsedDocument(
        text="",
        source_type="unknown",
        page_count=0,
        error=f"Unsupported file type for '{filename}'. Please upload a .pdf, .txt, or .md file.",
    )
