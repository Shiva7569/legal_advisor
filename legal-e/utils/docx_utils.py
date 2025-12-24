from io import BytesIO

def create_docx_bytes(title: str, body: str) -> BytesIO:
    """Return a BytesIO containing a .docx file with the given title and body.

    Uses python-docx if available; otherwise returns a BytesIO of a plain text file.
    """
    try:
        from docx import Document
    except Exception:
        # fallback to plain text bytes
        bio = BytesIO()
        bio.write((title + '\n\n' + body).encode('utf-8'))
        bio.seek(0)
        return bio

    doc = Document()
    if title:
        doc.add_heading(title, level=1)
    for line in body.split('\n'):
        doc.add_paragraph(line)

    bio = BytesIO()
    doc.save(bio)
    bio.seek(0)
    return bio
