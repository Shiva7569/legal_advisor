from io import BytesIO
import re
from html import escape


def _build_rich_pdf(title: str, body: str) -> BytesIO:
    from reportlab.lib.pagesizes import LETTER
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
    from reportlab.lib.colors import HexColor
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from reportlab.platypus.tableofcontents import TableOfContents
    from reportlab.lib.units import inch

    bio = BytesIO()
    doc = SimpleDocTemplate(
        bio,
        pagesize=LETTER,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54,
        title=(title or "Agreement"),
    )

    styles = getSampleStyleSheet()
    
    # Title style - centered, bold, large
    title_style = ParagraphStyle(
        'LegalTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=16,
        leading=22,
        alignment=TA_CENTER,
        textColor=HexColor('#111111'),
        spaceAfter=12,
        spaceBefore=0,
    )
    
    # Main section heading style - bold, large
    heading_style = ParagraphStyle(
        'LegalHeading',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        spaceBefore=6,
        spaceAfter=4,
        textColor=HexColor('#0D1B2A'),
        leftIndent=0,
    )
    
    # Subheading style - bold, medium
    subheading_style = ParagraphStyle(
        'LegalSubHeading',
        parent=styles['Heading3'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=14,
        spaceBefore=4,
        spaceAfter=2,
        textColor=HexColor('#1F2937'),
        leftIndent=14,
    )
    
    # Body paragraph style - justified
    para_style = ParagraphStyle(
        'LegalPara',
        parent=styles['BodyText'],
        fontName='Helvetica',
        fontSize=11,
        leading=16,
        spaceAfter=3,
        textColor=HexColor('#374151'),
        alignment=TA_JUSTIFY,
    )
    
    # Bullet point style
    bullet_style = ParagraphStyle(
        'LegalBullet',
        parent=para_style,
        leftIndent=28,
        firstLineIndent=-14,
        spaceAfter=4,
    )

    story = []
    
    # Add title
    if title:
        story.append(Paragraph(escape(title), title_style))
        story.append(Spacer(1, 8))

    lines = (body or '').replace('\r\n', '\n').replace('\r', '\n').split('\n')

    for raw in lines:
        line = raw.rstrip()
        
        if not line:
            story.append(Spacer(1, 2))
            continue

        # Detect main section headings (numbered or all-caps)
        is_number_heading = re.match(r'^\d+\.\s+([A-Z][A-Z\s&,()]+)$', line)
        is_upper_heading = line.isupper() and len(line) <= 90 and len(line.split()) <= 12 and not line.startswith('-')
        is_markdown_heading = line.startswith('**') and line.endswith('**')
        
        if is_number_heading or is_upper_heading or is_markdown_heading:
            clean_text = line.replace('**', '').strip()
            story.append(Paragraph(f"<b>{escape(clean_text)}</b>", heading_style))
            continue
        
        # Detect subheadings (e.g., "a) Subheading:")
        is_subheading = bool(re.match(r'^[a-z)]\s+[A-Z]|^[ivx]+\)\s+[A-Z]|^[A-Z][A-Za-z\s]+:\s*$', line))
        
        if is_subheading:
            story.append(Paragraph(f"<b>{escape(line)}</b>", subheading_style))
            continue

        # Detect bullet points
        if line.startswith('- ') or line.startswith('* ') or line.startswith('• '):
            bullet_text = line[2:].strip()
            # Handle inline bold in bullets
            bullet_text = _apply_inline_bold(bullet_text)
            story.append(Paragraph(f"• {bullet_text}", bullet_style))
            continue

        # Handle inline bold formatting (**text**)
        formatted_line = _apply_inline_bold(line)
        story.append(Paragraph(formatted_line, para_style))

    doc.build(story)
    bio.seek(0)
    return bio


def _apply_inline_bold(text: str) -> str:
    """Convert **text** markdown to <b>text</b> HTML tags for reportlab."""
    return re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', escape(text))


def create_pdf_bytes(title: str, body: str) -> BytesIO:
    """Return a BytesIO containing a professionally formatted PDF with the given title and body.

    Uses reportlab if available; otherwise falls back to docx/text BytesIO.
    """
    try:
        import reportlab  # noqa: F401
    except Exception:
        # Fallback to docx/text bytes
        try:
            from .docx_utils import create_docx_bytes
            return create_docx_bytes(title, body)
        except Exception:
            bio = BytesIO()
            bio.write((title + '\n\n' + body).encode('utf-8'))
            bio.seek(0)
            return bio

    return _build_rich_pdf(title, body)
