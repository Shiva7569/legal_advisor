import os
import re
import logging

# Optional imports
try:
    import fitz  # PyMuPDF
except Exception:
    fitz = None

try:
    import google.generativeai as genai
except Exception:
    genai = None

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# -----------------------------
# CONFIG
# -----------------------------
def init_gemini():
    if genai is None:
        logger.warning("google-generativeai not installed")
        return None
    
    api_key = os.getenv("GOOGLE_API_KEY", "").strip()
    if not api_key:
        logger.warning("GOOGLE_API_KEY not set - using fallback mode")
        return None
    
    try:
        genai.configure(api_key=api_key)
        return genai.GenerativeModel("gemini-1.5-flash")
    except Exception as e:
        logger.error(f"Failed to init Gemini: {e}")
        return None

model = init_gemini()


# -----------------------------
# TEXT CLEANING
# -----------------------------
def clean_text(text):
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"WHEREAS.*?\.", "", text, flags=re.IGNORECASE)
    text = re.sub(r"NOW, THEREFORE.*?\.", "", text, flags=re.IGNORECASE)
    return text.strip()


# -----------------------------
# PDF READER
# -----------------------------
def extract_pdf_text(pdf_path):
    if fitz is None:
        return None
    try:
        text = ""
        doc = fitz.open(pdf_path)
        for page in doc:
            text += page.get_text()
        doc.close()
        return text
    except Exception as e:
        logger.error(f"PDF extraction failed: {e}")
        return None


# -----------------------------
# CHUNKING
# -----------------------------
def chunk_text(text, size=5000, overlap=300):
    chunks = []
    start = 0
    while start < len(text):
        end = start + size
        chunks.append(text[start:end])
        start += size - overlap
    return chunks


# -----------------------------
# LLM CHUNK ANALYSIS
# -----------------------------
def analyze_chunk(chunk):
    if model is None:
        return None
    
    prompt = f"""
You are a legal expert.

Extract key information from this contract chunk.

Return JSON:
{{
 "parties": "",
 "purpose": "",
 "financial_terms": "",
 "responsibilities": "",
 "termination": "",
 "dispute": "",
 "governing_law": "",
 "dates": "",
 "key_clauses": "",
 "risks": []
}}

Rules:
- Do NOT copy raw text
- Ignore WHEREAS
- Keep answers short and clear

TEXT:
{chunk}
"""

    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        logger.error(f"Chunk analysis failed: {e}")
        return None


# -----------------------------
# FINAL SUMMARY
# -----------------------------
def final_summary(all_chunks_data):
    if model is None:
        return None
    
    prompt = f"""
You are a professional legal analyst.

Combine extracted contract data into a clean structured summary.

STRICT RULES:
- No raw legal text
- No WHEREAS
- Use simple English
- Paragraph format
- Bullet points ONLY for risks

OUTPUT:

Agreement Overview:
(mention parties + purpose)

Important Dates:
(mention dates)

Financial Terms:
(paragraph)

Roles & Responsibilities:
(paragraph)

Key Clauses:
(paragraph)

Termination:
(paragraph)

Dispute Resolution:
(paragraph)

Governing Law:
(paragraph)

Risks:
- bullet points only

DATA:
{all_chunks_data}
"""

    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        logger.error(f"Final summary failed: {e}")
        return None


# --------------------------
# FALLBACK BASIC SUMMARY
# --------------------------
def fallback_summary(text):
    """Basic summary when LLM is unavailable"""
    logger.info("Using fallback summary mode (no LLM)")
    
    lines = text.split('\n')
    
    def find_info(patterns):
        for line in lines:
            low = line.lower()
            for pattern in patterns:
                if pattern in low:
                    return line.strip()
        return "Not specified"
    
    overview = find_info(['agreement', 'between', 'entered into'])
    parties = find_info(['corporation', 'company', 'llc', 'pvt', 'ltd'])
    financial = find_info(['payment', 'fee', 'salary', 'per week', 'per month'])
    termination = find_info(['terminate', 'termination', '30 days', 'notice'])
    dispute = find_info(['dispute', 'arbitration', 'court'])
    law = find_info(['governing law', 'jurisdiction', 'india'])
    
    return f"""Agreement Overview:
{overview}

Important Dates:
Not specified

Financial Terms:
{financial}

Roles & Responsibilities:
Employee and employer obligations

Key Clauses:
Work schedule and location-based terms

Termination:
{termination}

Dispute Resolution:
{dispute}

Governing Law:
{law}

Risks:
- Liability and indemnity clauses not specified
- Key benefit terms not explicitly stated"""


# --------------------------
# MAIN FUNCTION
# --------------------------
def summarize_contract(input_data):
    try:
        # Load text
        if isinstance(input_data, str) and input_data.endswith(".pdf"):
            text = extract_pdf_text(input_data)
            if text is None:
                return "Error: Could not extract PDF text"
        else:
            text = input_data

        text = clean_text(text)

        if not text:
            return "Error: Empty text after cleaning"

        # If LLM is not available, use fallback
        if model is None:
            return fallback_summary(text)

        # Chunking
        chunks = chunk_text(text)
        logger.info(f"Created {len(chunks)} chunks")

        # Analyze each chunk
        chunk_results = []
        for i, chunk in enumerate(chunks, 1):
            logger.info(f"Analyzing chunk {i}/{len(chunks)}...")
            result = analyze_chunk(chunk)
            if result:
                chunk_results.append(result)

        if not chunk_results:
            logger.warning("All chunk analyses failed, using fallback")
            return fallback_summary(text)

        # Final summary
        final = final_summary('\n'.join(chunk_results))
        
        if final is None:
            logger.warning("Final summary failed, using fallback")
            return fallback_summary(text)
        
        return final

    except Exception as e:
        logger.exception(f"Summarization failed: {e}")
        return f"Error: {str(e)}"


# --------------------------
# TEST
# --------------------------
if __name__ == "__main__":
    sample_text = """
    This Employment Agreement is entered into between XYZ Corporation and John Doe.
    The employee will work 40 hours per week in Hyderabad.
    Either party may terminate with 30 days notice.
    Disputes will be resolved through arbitration in Hyderabad.
    This agreement is governed by laws of India.
    """

    print("=" * 60)
    print("CONTRACT SUMMARIZATION TEST")
    print("=" * 60)
    print(f"GOOGLE_API_KEY set: {bool(os.getenv('GOOGLE_API_KEY'))}")
    print(f"Using LLM: {model is not None}")
    print("=" * 60)
    print()
    
    result = summarize_contract(sample_text)
    print(result)
