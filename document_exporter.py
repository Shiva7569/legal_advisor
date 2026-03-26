"""Export generated agreements into DOCX format."""

import io

from docx import Document
from docx.shared import Pt


def agreement_text_to_docx(agreement_text, agreement_type):
    doc = Document()

    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(11)

    title = (agreement_type or "Legal Agreement").strip()
    heading = doc.add_heading(title, level=1)
    heading.alignment = 1

    for line in (agreement_text or "").split("\n"):
        text = line.strip()
        if not text:
            doc.add_paragraph("")
            continue

        # Promote short heading-like lines for readability.
        if len(text) <= 60 and text.replace(" ", "").isalpha() and text == text.title():
            doc.add_heading(text, level=2)
        else:
            doc.add_paragraph(text)

    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer
