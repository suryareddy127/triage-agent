import logging
from pathlib import Path

import pdfplumber
from pptx import Presentation

logger = logging.getLogger(__name__)


def extract_text(file_path: str, suffix: str) -> str:
    """Extract plain text from a PDF or PPTX file."""
    normalized_suffix = suffix.lower()
    if normalized_suffix == ".pptx":
        return _extract_pptx(file_path)
    if normalized_suffix == ".pdf":
        return _extract_pdf(file_path)
    raise ValueError(f"Unsupported file type: {suffix}")


def _extract_pptx(file_path: str) -> str:
    presentation = Presentation(file_path)
    sections: list[str] = []

    for slide_num, slide in enumerate(presentation.slides, start=1):
        slide_parts: list[str] = []

        for shape in slide.shapes:
            if shape.has_text_frame:
                text = shape.text_frame.text.strip()
                if text:
                    slide_parts.append(text)
            if shape.has_table:
                for row in shape.table.rows:
                    row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                    if row_text:
                        slide_parts.append(row_text)

        slide_text = "\n".join(slide_parts).strip()
        if not slide_text:
            logger.warning("Slide %d in %s appears to be image-only or empty", slide_num, Path(file_path).name)
        sections.append(f"## Slide {slide_num}\n{slide_text}")

    return "\n\n".join(sections)


def _extract_pdf(file_path: str) -> str:
    sections: list[str] = []

    with pdfplumber.open(file_path) as pdf:
        for page_num, page in enumerate(pdf.pages, start=1):
            page_text = (page.extract_text() or "").strip()
            if not page_text:
                logger.warning("Page %d in %s appears to be image-only or empty", page_num, Path(file_path).name)
            sections.append(f"## Page {page_num}\n{page_text}")

    return "\n\n".join(sections)