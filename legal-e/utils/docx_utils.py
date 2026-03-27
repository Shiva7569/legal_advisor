from io import BytesIO
import re
from docx.shared import Pt, RGBColor

def create_docx_bytes(title: str, body: str) -> BytesIO:
    """Return a BytesIO containing a .docx file with professional legal formatting.
    
    Detects section headings, bold text, bullet points, and formats accordingly.
    Uses python-docx if available; otherwise returns a BytesIO of a plain text file.
    """
    try:
        from docx import Document
        from docx.shared import Pt
        from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
    except Exception:
        # fallback to plain text bytes
        bio = BytesIO()
        bio.write((title + '\n\n' + body).encode('utf-8'))
        bio.seek(0)
        return bio

    doc = Document()
    
    # Set up default font
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Calibri'
    font.size = Pt(11)
    
    # Add title
    if title:
        title_heading = doc.add_heading(title, level=0)
        title_heading.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        if title_heading.runs:
            title_heading.runs[0].font.size = Pt(16)
            title_heading.runs[0].font.color.rgb = RGBColor(0, 0, 0)
            title_heading.runs[0].bold = True
        title_heading.paragraph_format.space_after = Pt(6)
        title_heading.paragraph_format.space_before = Pt(0)
    
    lines = (body or '').replace('\r\n', '\n').replace('\r', '\n').split('\n')
    
    for raw in lines:
        line = raw.rstrip()
        
        # Skip empty lines but add minimal spacing
        if not line:
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(2)
            continue
        
        # Detect main section headings (e.g., "1. SECTION NAME" or "SECTION NAME" in caps)
        is_numbered_heading = re.match(r'^\d+\.\s+([A-Z][A-Z\s&,]+)$', line)
        is_upper_heading = line.isupper() and len(line) <= 90 and not line.startswith('-') and not line.startswith('*')
        is_markdown_heading = line.startswith('**') and line.endswith('**')
        
        if is_numbered_heading or is_upper_heading or is_markdown_heading:
            # Clean up markdown
            display_text = line.replace('**', '').strip()
            heading = doc.add_heading(display_text, level=1)
            heading.runs[0].font.size = Pt(12)
            heading.runs[0].bold = True
            heading.runs[0].font.color.rgb = RGBColor(0, 0, 0)
            heading.paragraph_format.space_before = Pt(4)
            heading.paragraph_format.space_after = Pt(3)
            continue
        
        # Detect subheadings (e.g., "a) Subheading" or text followed by colon)
        is_subheading = bool(re.match(r'^[a-z]\)\s+[A-Z]|^[ivx]+\)\s+[A-Z]|^[A-Z][A-Za-z\s]+:\s*$', line))
        
        if is_subheading:
            p = doc.add_paragraph(line, style='List Bullet')
            p.paragraph_format.left_indent = 720000  # 0.5 inch indent
            for run in p.runs:
                run.font.size = Pt(11)
                run.bold = True
            continue
        
        # Detect bullet points
        if line.startswith('- ') or line.startswith('* ') or line.startswith('• '):
            bullet_text = line[2:].strip()
            p = doc.add_paragraph(bullet_text, style='List Bullet')
            p.paragraph_format.left_indent = 720000
            for run in p.runs:
                run.font.size = Pt(11)
            continue
        
        # Handle inline bold formatting (**text** or bold text markers)
        if '**' in line:
            p = doc.add_paragraph()
            parts = line.split('**')
            for i, part in enumerate(parts):
                if i > 0:  # Every other part is bold
                    run = p.add_run(part)
                    run.bold = (i % 2 == 1)
                    run.font.size = Pt(11)
                else:
                    run = p.add_run(part)
                    run.font.size = Pt(11)
            continue
        
        # Regular paragraph
        p = doc.add_paragraph(line, style='Normal')
        p.paragraph_format.space_after = Pt(2)
        for run in p.runs:
            run.font.size = Pt(11)
            run.font.name = 'Calibri'
    
    bio = BytesIO()
    doc.save(bio)
    bio.seek(0)
    return bio
