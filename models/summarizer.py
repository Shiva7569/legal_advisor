try:
    import fitz  # PyMuPDF
except Exception:
    fitz = None
import re
from datetime import datetime, timedelta
import json

try:
    from transformers import pipeline
except Exception:
    pipeline = None

# Lazily initialize so app startup does not fail when ML backends are unavailable.
_summarizer = None
_summarizer_error = None


def _get_summarizer():
    global _summarizer, _summarizer_error
    if _summarizer is not None or _summarizer_error is not None:
        return _summarizer

    if pipeline is None:
        _summarizer_error = "transformers pipeline unavailable"
        return None

    try:
        _summarizer = pipeline("summarization", model="sshleifer/distilbart-cnn-12-6")
        return _summarizer
    except Exception as e:
        _summarizer_error = str(e)
        return None


def _clean_text(text):
    """Remove extra whitespace and normalize text."""
    return re.sub(r'\s+', ' ', text or "").strip()


def _split_sentences(text):
    """Split text into sentences."""
    cleaned = _clean_text(text)
    if not cleaned:
        return []
    parts = re.split(r'(?<=[.!?])\s+', cleaned)
    return [p.strip() for p in parts if len(p.strip()) > 30]


def _fallback_summary(text):
    """Lightweight fallback: first few sentence-like chunks from the document."""
    sentences = _split_sentences(text)
    if sentences:
        return " ".join(sentences[:5])
    return text[:500] if text else "Summary unavailable."


def _detect_document_type(text):
    """Detect the type of legal document based on keywords."""
    text_lower = _clean_text(text).lower()
    
    # Document type detection with multiple keywords
    type_indicators = {
        'nda': ['non-disclosure', 'confidential information', 'disclosing party', 'receiving party', 'nda'],
        'employment': ['employment', 'employer', 'employee', 'salary', 'position', 'employment agreement'],
        'lease': ['lease', 'tenant', 'landlord', 'rent', 'property', 'lessee'],
        'purchase': ['purchase', 'seller', 'buyer', 'sale', 'purchase price', 'earnest money'],
        'service': ['service agreement', 'service provider', 'client', 'service description'],
        'partnership': ['partnership', 'partner', 'partnership agreement', 'capital contribution'],
    }
    
    scores = {}
    for doc_type, keywords in type_indicators.items():
        score = sum(1 for kw in keywords if kw in text_lower)
        scores[doc_type] = score
    
    detected = max(scores, key=scores.get) if scores else 'general'
    return detected


def extract_parties(text):
    """Extract parties from document."""
    text_lower = _clean_text(text).lower()
    parties = []
    
    # Pattern matching for various party identifiers
    patterns = [
        r"(?:disclosing|receiving|first|party a)\s*[:\-–]\s*([^,\n]+)",
        r"(?:company|organization|seller|landlord|employer)\s*[:\-–]\s*([^,\n]+)",
        r"(?:individual|buyer|tenant|employee)\s*[:\-–]\s*([^,\n]+)",
    ]
    
    for pattern in patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        parties.extend([m.strip() for m in matches if m.strip()])
    
    if parties:
        unique_parties = list(dict.fromkeys(parties))  # Remove duplicates while preserving order
        return "<br>".join(f"• {party}" for party in unique_parties[:4])
    
    return "Not clearly identified - Please verify parties manually"


def extract_dates(text):
    """Extract all dates from document."""
    # Pattern for various date formats
    date_patterns = [
        r'\b(?:0?[1-9]|1[0-2])[/-](?:0?[1-9]|[12]\d|3[01])[/-](\d{2,4})',  # MM/DD/YYYY or similar
        r'\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4}',
        r'\b\d{4}-(?:0?[1-9]|1[0-2])-(?:0?[1-9]|[12]\d|3[01])\b',  # YYYY-MM-DD
    ]
    
    dates = []
    for pattern in date_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        dates.extend(matches)
    
    if dates:
        unique_dates = list(dict.fromkeys(dates))[:5]  # Limit to 5 dates
        return "<br>".join(f"• {date}" for date in unique_dates)
    
    return "No dates found - Please verify manually"


def identify_critical_risks(text):
    """Identify critical legal risks in document."""
    text_lower = _clean_text(text).lower()
    risks = []
    
    # Critical risk markers
    risk_checks = [
        ("Unlimited liability", "unlimited liability" in text_lower and "limitation" not in text_lower),
        ("Ambiguous termination", "termination" not in text_lower and "duration" not in text_lower),
        ("Missing payment terms", "payment" not in text_lower and "fee" not in text_lower),
        ("No dispute resolution", "dispute" not in text_lower and "arbitration" not in text_lower),
        ("Unrestricted IP usage", "intellectual property" not in text_lower or "license" not in text_lower),
        ("Missing confidentiality scope", "confidential" in text_lower and "scope" not in text_lower),
        ("No termination clause", "termination" not in text_lower and "cancel" not in text_lower),
        ("Missing jurisdiction", "jurisdiction" not in text_lower and "governing law" not in text_lower),
    ]
    
    for risk_name, condition in risk_checks:
        if condition:
            risks.append(risk_name)
    
    return risks if risks else ["No critical risks detected"]


def identify_key_obligations(text):
    """Extract key obligations from document."""
    text_lower = _clean_text(text).lower()
    obligations = []
    
    obligation_keywords = [
        ("Maintain confidentiality", ["confidential", "disclosure", "secret"]),
        ("Ensure timely payment", ["payment", "invoice", "due", "compensat"]),
        ("Provide professional services", ["service", "professional", "deliver"]),
        ("Comply with laws", ["law", "comply", "regulation", "statute"]),
        ("Maintain records", ["record", "document", "maintain", "keep"]),
        ("Accept liability", ["liable", "liability", "responsible"]),
        ("Respect intellectual property", ["intellectual property", "patent", "copyright", "trademark"]),
        ("Grant rights", ["grant", "license", "permission"]),
    ]
    
    for oblig, keywords in obligation_keywords:
        if any(kw in text_lower for kw in keywords):
            obligations.append(oblig)
    
    return obligations[:6] if obligations else ["Obligations not clearly identified"]


def calculate_compliance_score(risks):
    """Calculate compliance/quality score based on risks."""
    if not risks or risks == ["No critical risks detected"]:
        return 95
    
    critical_count = len(risks)
    score = max(0, 100 - (critical_count * 12))
    return score


def build_professional_summary(doc_type, text, summary):
    """Build a professional structured HTML summary."""
    parties = extract_parties(text)
    dates = extract_dates(text)
    risks = identify_critical_risks(text)
    obligations = identify_key_obligations(text)
    score = calculate_compliance_score(risks)
    
    # Document type descriptions
    type_descriptions = {
        'nda': 'Non-Disclosure Agreement - Protects confidential business information',
        'employment': 'Employment Agreement - Defines employment terms and conditions',
        'lease': 'Lease Agreement - Outlines property rental terms',
        'purchase': 'Purchase Agreement - Documents sale of goods or property',
        'service': 'Service Agreement - Defines services to be provided',
        'partnership': 'Partnership Agreement - Establishes partnership obligations',
        'general': 'Legal Agreement - General legal document'
    }
    
    description = type_descriptions.get(doc_type, type_descriptions['general'])
    
    # Build HTML summary with JSON structure for frontend
    summary_data = {
        "document_type": doc_type.upper(),
        "description": description,
        "executive_summary": summary[:500] + "..." if len(summary) > 500 else summary,
        "parties": parties,
        "dates": dates,
        "key_obligations": obligations,
        "critical_risks": risks,
        "compliance_score": score,
        "full_summary": summary
    }
    
    return summary_data


def summarize_pdf(pdf_path):
    """Extract text from PDF and generate structured summary."""
    if fitz is None:
        return json.dumps({
            "error": "PyMuPDF not available. Install 'PyMuPDF' package.",
            "document_type": "unknown"
        })

    text = ""
    try:
        doc = fitz.open(pdf_path)
        for page in doc:
            text += page.get_text()
        doc.close()
    except Exception as e:
        return json.dumps({
            "error": f"Error reading PDF: {str(e)}",
            "document_type": "unknown"
        })

    if not text.strip():
        return json.dumps({
            "error": "No text found in the document",
            "document_type": "unknown"
        })

    # Detect document type and generate summary
    doc_type = _detect_document_type(text)
    short_text = text[:4000]
    
    try:
        # Try to use ML summarizer if available
        summarizer = _get_summarizer()
        if summarizer is not None:
            try:
                summary_result = summarizer(short_text, max_length=512, min_length=100, do_sample=False)
                raw_summary = summary_result[0]['summary_text']
            except:
                raw_summary = _fallback_summary(short_text)
        else:
            raw_summary = _fallback_summary(short_text)
        
        # Build professional summary
        summary_data = build_professional_summary(doc_type, text, raw_summary)
        
        return json.dumps(summary_data)
    except Exception as e:
        return json.dumps({
            "error": f"Summarization failed: {str(e)}",
            "document_type": doc_type
        })