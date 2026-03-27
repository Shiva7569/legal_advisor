import os
import re
import fitz  # PyMuPDF
import google.generativeai as genai

# -----------------------------
# CONFIG
# -----------------------------
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
model = genai.GenerativeModel("gemini-1.5-flash")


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
    text = ""
    doc = fitz.open(pdf_path)
    for page in doc:
        text += page.get_text()
    doc.close()
    return text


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

    response = model.generate_content(prompt)
    return response.text


# -----------------------------
# FINAL SUMMARY
# -----------------------------
def final_summary(all_chunks_data):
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

    response = model.generate_content(prompt)
    return response.text


# -----------------------------
# MAIN FUNCTION
# -----------------------------
def summarize_contract(input_data):

    # Load text
    if isinstance(input_data, str) and input_data.endswith(".pdf"):
        text = extract_pdf_text(input_data)
    else:
        text = input_data

    text = clean_text(text)

    # Chunking
    chunks = chunk_text(text)

    # Analyze each chunk
    chunk_results = []
    for chunk in chunks:
        result = analyze_chunk(chunk)
        chunk_results.append(result)

    # Final summary
    final = final_summary(chunk_results)

    return final


# -----------------------------
# TEST
# -----------------------------
if __name__ == "__main__":
    sample_text = """
    This Employment Agreement is entered into between XYZ Corporation and John Doe.
    The employee will work 40 hours per week in Hyderabad.
    Either party may terminate with 30 days notice.
    Disputes will be resolved through arbitration in Hyderabad.
    """

    print(summarize_contract(sample_text))
