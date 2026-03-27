import re
from datetime import datetime, timedelta
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Optional imports
try:
    import fitz  # PyMuPDF
except Exception:
    fitz = None

try:
    from transformers import pipeline
    summarizer = pipeline("summarization", model="sshleifer/distilbart-cnn-12-6")
except Exception:
    summarizer = None


def extract_parties(text):
    disclosing = ""
    receiving = ""
    disclosing_match = re.search(
        r"Disclosing Party\s*[:\-–]\s*(.+?)(?:,|\n|$)", text, re.IGNORECASE
    )
    receiving_match = re.search(
        r"Receiving Party\s*[:\-–]\s*(.+?)(?:,|\n|$)", text, re.IGNORECASE
    )
    if disclosing_match:
        disclosing = disclosing_match.group(1).strip()
    if receiving_match:
        receiving = receiving_match.group(1).strip()

    if not disclosing and not receiving:
        return "[Parties not found. Please verify manually.]"
    return f"Disclosing Party: {disclosing}\nReceiving Party: {receiving}"


def extract_dates(text):
    date_match = re.search(
        r"(\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4})",
        text,
    )
    if date_match:
        try:
            start_date = datetime.strptime(
                date_match.group(1).replace(",", ""), "%B %d %Y"
            )
            end_date = start_date + timedelta(days=365 * 2)
            return f"Agreement Date: {start_date.strftime('%B %d, %Y')}\nAgreement Expiration: {end_date.strftime('%B %d, %Y')}"
        except:
            pass
    return "[Dates not clearly found. Please verify manually.]"


def identify_risks(text):
    risks = []
    if "reasonably understood" in text:
        risks.append("Ambiguous phrase: 'reasonably understood' may be misinterpreted.")
    if "remedy" not in text and "breach" in text:
        risks.append("Missing remedies for breach of confidentiality.")
    if "return" not in text and "destroy" not in text:
        risks.append("No mention of return or destruction of confidential info.")
    if "signature" not in text and "signed" not in text:
        risks.append("Possible missing signatures.")
    if "term" not in text and "duration" not in text:
        risks.append("Missing agreement duration clause.")

    if not risks:
        risks.append("No major risks detected.")
    return risks


def calculate_compliance_score(risks):
    total_possible = 5
    penalty = len([r for r in risks if "Missing" in r or "Ambiguous" in r])
    return max(0, 100 - penalty * 20)


def summarize_pdf(pdf_path):
    text = ""
    try:
        if fitz is None:
            return "⚠️ PyMuPDF not available; cannot read PDF for summarization."
        doc = fitz.open(pdf_path)
        for page in doc:
            text += page.get_text()
        doc.close()
    except Exception as e:
        return f"Error reading PDF: {str(e)}"

    if not text.strip():
        return "⚠️ No text found in the document."

    short_text = text[:3000]
    try:
        if summarizer is None:
            raw_summary = (
                f"[Stub summary] Document length: {len(text)} characters."
            )
        else:
            summary_result = summarizer(
                short_text, max_length=512, min_length=100, do_sample=False
            )
            raw_summary = summary_result[0]["summary_text"]

        parties = extract_parties(text)
        dates = extract_dates(text)
        risks = identify_risks(text)
        score = calculate_compliance_score(risks)

        structured_summary = f"""
NDA SUMMARY REPORT
{'='*50}

PURPOSE:
This document is a Non-Disclosure Agreement (NDA), 
outlining obligations to protect confidential information.

PARTIES:
{parties}

KEY CLAUSES:
{raw_summary}

IMPORTANT DATES:
{dates}

LEGAL DUTIES:
Ensure confidentiality, limit disclosure, and restrict use of shared information.

RISKS DETECTED:
""" + "\n".join(f"- {r}" for r in risks) + f"""

COMPLIANCE SCORE: {score}/100
"""
        return structured_summary.strip()

    except Exception as e:
        return f"Summarization failed: {str(e)}"


def summarize_text(text):
    """Text-based NDA summarization"""
    try:
        short_text = text[:3000]
        
        if summarizer is None:
            raw_summary = f"[Stub summary] Document length: {len(text)} characters."
        else:
            summary_result = summarizer(
                short_text, max_length=512, min_length=100, do_sample=False
            )
            raw_summary = summary_result[0]["summary_text"]

        parties = extract_parties(text)
        dates = extract_dates(text)
        risks = identify_risks(text)
        score = calculate_compliance_score(risks)

        structured_summary = f"""
NDA SUMMARY REPORT
{'='*50}

PURPOSE:
This document is a Non-Disclosure Agreement (NDA), 
outlining obligations to protect confidential information.

PARTIES:
{parties}

KEY CLAUSES:
{raw_summary}

IMPORTANT DATES:
{dates}

LEGAL DUTIES:
Ensure confidentiality, limit disclosure, and restrict use of shared information.

RISKS DETECTED:
""" + "\n".join(f"- {r}" for r in risks) + f"""

COMPLIANCE SCORE: {score}/100
"""
        return structured_summary.strip()

    except Exception as e:
        return f"Summarization failed: {str(e)}"


# TEST
if __name__ == "__main__":
    sample_nda = """
    NON-DISCLOSURE AGREEMENT
    
    This NDA is entered into between:
    
    Disclosing Party: TechCorp Inc.
    Receiving Party: DesignStudio LLC
    
    Effective Date: January 15, 2024
    
    1. CONFIDENTIALITY OBLIGATIONS
    The Receiving Party agrees to keep all confidential information 
    in strict confidence for a period of 2 years.
    
    2. USE RESTRICTIONS
    Confidential information shall only be used for the purpose stated 
    in this agreement. No disclosure to third parties without prior written consent.
    
    3. RETURN OF MATERIALS
    Upon termination, all confidential documents must be returned or destroyed.
    
    4. BREACH REMEDIES
    In case of breach, the Disclosing Party may seek injunctive relief 
    and monetary damages.
    
    5. TERM AND DURATION
    This agreement shall remain in effect for two years from the date above.
    
    6. SIGNATURE CLAUSE
    Both parties acknowledge and sign below to indicate their acceptance.
    """

    print("="*70)
    print("NDA SUMMARIZATION TEST")
    print("="*70)
    print(f"HuggingFace Transformer Available: {summarizer is not None}")
    print(f"PyMuPDF Available: {fitz is not None}")
    print("="*70)
    print()
    
    result = summarize_text(sample_nda)
    print(result)
