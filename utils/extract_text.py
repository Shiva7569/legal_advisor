try:
    import fitz  # PyMuPDF
except Exception:
    fitz = None

try:
    from docx import Document
except Exception:
    Document = None
import os

# Lazy load transformers to avoid Python 3.13 compatibility issues
pipeline = None

# Load Hugging Face Named Entity Recognition pipeline lazily.
_ner_pipeline = None
_ner_error = None


def _get_ner_pipeline():
    global _ner_pipeline, _ner_error, pipeline
    if _ner_pipeline is not None or _ner_error is not None:
        return _ner_pipeline
    
    # Lazy import transformers only when needed
    if pipeline is None:
        try:
            from transformers import pipeline as tf_pipeline
            pipeline = tf_pipeline
        except Exception as e:
            _ner_error = f"transformers import failed: {str(e)}"
            return None
    
    try:
        _ner_pipeline = pipeline("ner", grouped_entities=True)
        return _ner_pipeline
    except Exception as e:
        _ner_error = str(e)
        return None

# ✅ Function 1: Extract text from PDF or DOCX
def extract_text_from_file(file_path):
    text = ""
    ext = os.path.splitext(file_path)[1].lower()

    try:
        if ext == ".pdf":
            if fitz is None:
                return "", "PyMuPDF is not installed in the active environment."
            doc = fitz.open(file_path)
            for page in doc:
                text += page.get_text()
            doc.close()
        elif ext == ".docx":
            if Document is None:
                return "", "python-docx is not installed in the active environment."
            doc = Document(file_path)
            for para in doc.paragraphs:
                text += para.text + "\n"
        else:
            return "", "Unsupported file format."
    except Exception as e:
        return "", f"Error reading file: {str(e)}"

    return text.strip(), None

# ✅ Function 2: Extract entities (NER)
def extract_entities(filepath):
    if fitz is None:
        return "⚠️ PyMuPDF is not installed in the active environment."

    try:
        # Extract text from PDF
        doc = fitz.open(filepath)
        text = ""
        for page in doc:
            text += page.get_text()
        doc.close()
    except Exception as e:
        return f"⚠️ Error reading PDF: {str(e)}"

    if not text.strip():
        return "⚠️ No readable text found in the document."

    # Limit text size for NER model
    text = text[:2000]

    # Run NER
    try:
        ner_pipeline = _get_ner_pipeline()
        if ner_pipeline is None:
            return "⚠️ NER backend is unavailable. Install compatible transformers/torch packages."
        entities = ner_pipeline(text)
    except Exception as e:
        return f"⚠️ Named Entity Recognition failed: {str(e)}"

    # Organize entities by label
    grouped = {}
    for ent in entities:
        label = ent["entity_group"]
        word = ent["word"].strip()
        if label not in grouped:
            grouped[label] = set()
        grouped[label].add(word)

    # Format output as HTML
    formatted = "<div style='line-height:1.8;'>"
    for label, words in grouped.items():
        words_str = ", ".join(sorted(words))
        formatted += f"<b style='color:#9c7700'>{label}:</b> {words_str}<br>"
    formatted += "</div>"

    return formatted
