from flask import Flask, render_template, request, jsonify, send_file, redirect
import os
import io
from datetime import datetime
from werkzeug.utils import secure_filename
from models.summarizer import summarize_pdf
from models.query_model import answer_query
from models.drafter import generate_draft
from utils.extract_text import extract_entities
from agreement_generator import generate_agreement
from document_exporter import agreement_text_to_docx

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

AGREEMENT_BASE_FIELDS = [
    'agreement_type',
    'party1_name',
    'party2_name',
    'business_purpose',
    'roles_responsibilities',
    'financial_terms',
    'start_date',
    'duration_end_date',
    'jurisdiction',
    'additional_conditions',
]

AGREEMENT_FIELD_ALIASES = {
    'party1': 'party1_name',
    'party2': 'party2_name',
    'roles': 'roles_responsibilities',
    'duration': 'duration_end_date',
    'additional_terms': 'additional_conditions',
}

REQUIRED_FIELDS = {
    'nda': [
        'disclosing_party', 'receiving_party', 'effective_date', 'duration',
        'jurisdiction', 'purpose', 'confidential_info'
    ],
    'employment': [
        'employer_name', 'employee_name', 'position', 'start_date',
        'employment_type', 'salary', 'work_hours', 'jurisdiction', 'benefits'
    ],
    'service': [
        'provider_name', 'client_name', 'start_date', 'end_date',
        'payment_amount', 'payment_schedule', 'jurisdiction', 'service_description'
    ],
    'partnership': [
        'partner1_name', 'partner2_name', 'business_name', 'duration',
        'capital_partner1', 'capital_partner2', 'profit_split', 'jurisdiction',
        'business_purpose'
    ],
    'lease': [
        'landlord_name', 'tenant_name', 'monthly_rent', 'security_deposit',
        'lease_start', 'lease_end', 'jurisdiction', 'property_address'
    ],
    'purchase': [
        'seller_name', 'buyer_name', 'purchase_price', 'delivery_date',
        'payment_terms', 'jurisdiction', 'item_description'
    ],
}


def _validate_employment_hours(fields):
    """Ensure employment daily working hours are realistic and numeric."""
    raw_hours = str((fields or {}).get('work_hours', '')).strip()
    if not raw_hours:
        return None

    if not raw_hours.isdigit():
        return 'Work hours must be a whole number of hours per day.'

    hours = int(raw_hours)
    if hours < 1 or hours > 24:
        return 'Work hours must be between 1 and 24 hours per day.'

    return None


# -------------------- ROUTES --------------------

@app.route('/')
def index():
    source = (request.args.get('from') or '').strip()
    if source.startswith('5000_'):
        return redirect('/draft', code=302)
    return render_template('index.html')


@app.route('/summarization')
def summarization_page():
    return render_template('summarization.html')


@app.route('/document_query')
def query_page():
    return render_template('document_query.html')


@app.route('/draft', methods=['GET'])
def draft_page():
    return render_template('draft.html')


@app.route('/agreement', methods=['GET'])
def agreement_page():
    return render_template('agreement_index.html')


@app.route('/agreement/generate', methods=['POST'])
def agreement_generate_route():
    payload = {
        key: (value or '').strip()
        for key, value in request.form.items()
    }

    # Accept template-style field names and map to canonical keys.
    for source_key, target_key in AGREEMENT_FIELD_ALIASES.items():
        source_value = (payload.get(source_key) or '').strip()
        target_value = (payload.get(target_key) or '').strip()
        if source_value and not target_value:
            payload[target_key] = source_value

    for field in AGREEMENT_BASE_FIELDS:
        payload.setdefault(field, '')

    required = ['agreement_type', 'party1_name', 'party2_name']

    missing = [key for key in required if not str(payload.get(key, '')).strip()]
    if missing:
        return jsonify({
            "error": "Missing required agreement fields.",
            "missing_fields": missing,
        }), 400

    generation = generate_agreement(payload)
    agreement_text = generation.get("agreement_text", "").strip()

    if not agreement_text:
        return jsonify({"error": "Agreement generation failed."}), 500

    return render_template(
        'result.html',
        payload=payload,
        generation=generation,
        agreement_text=agreement_text,
    )


@app.route('/agreement/download', methods=['POST'])
def agreement_download_route():
    agreement_text = (request.form.get('agreement_text') or '').strip()
    agreement_type = (request.form.get('agreement_type') or 'agreement').strip()

    if not agreement_text:
        return jsonify({"error": "No agreement text provided."}), 400

    buffer = agreement_text_to_docx(agreement_text, agreement_type)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"{agreement_type.replace(' ', '_').lower()}_{timestamp}.docx"

    return send_file(
        buffer,
        mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        as_attachment=True,
        download_name=filename,
    )


@app.route('/generate_draft', methods=['POST'])
def generate_draft_route():
    data = request.get_json(silent=True) or {}
    agreement_type = (data.get('agreement_type') or '').strip().lower()
    fields = data.get('fields') or {}

    if not agreement_type:
        return jsonify({"error": "Agreement type is required."}), 400

    expected = REQUIRED_FIELDS.get(agreement_type)
    if not expected:
        return jsonify({"error": "Unsupported agreement type."}), 400

    missing = [key for key in expected if not str(fields.get(key, '')).strip()]
    if missing:
        return jsonify({
            "error": "Please fill all required fields before generating the agreement.",
            "missing_fields": missing
        }), 400

    if agreement_type == 'employment':
        work_hour_error = _validate_employment_hours(fields)
        if work_hour_error:
            return jsonify({"error": work_hour_error}), 400

    try:
        draft_text = generate_draft(agreement_type, fields)
    except Exception as exc:
        return jsonify({"error": f"Agreement generation failed: {exc}"}), 500

    return jsonify({"draft": draft_text})


@app.route('/download_draft', methods=['POST'])
def download_draft():
    data = request.get_json(silent=True) or {}
    draft_text = (data.get('draft_text') or '').strip()
    fmt = (data.get('format') or 'docx').lower()
    agreement_type = (data.get('agreement_type') or 'agreement').replace(' ', '_')

    if not draft_text:
        return jsonify({"error": "No draft text provided."}), 400

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"{agreement_type}_{timestamp}"

    if fmt == 'pdf':
        from fpdf import FPDF
        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_page()
        pdf.set_font('Courier', size=10)
        for line in draft_text.split('\n'):
            safe_line = line.encode('latin-1', 'replace').decode('latin-1')
            pdf.multi_cell(0, 6, txt=safe_line)
        pdf_bytes = bytes(pdf.output())
        return send_file(
            io.BytesIO(pdf_bytes),
            mimetype='application/pdf',
            as_attachment=True,
            download_name=f"{filename}.pdf"
        )
    else:
        from docx import Document
        from docx.shared import Pt
        doc = Document()
        style = doc.styles['Normal']
        style.font.name = 'Courier New'
        style.font.size = Pt(10)
        for line in draft_text.split('\n'):
            doc.add_paragraph(line)
        buf = io.BytesIO()
        doc.save(buf)
        buf.seek(0)
        return send_file(
            buf,
            mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            as_attachment=True,
            download_name=f"{filename}.docx"
        )


# ------------------ SUMMARIZATION ------------------

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400

    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'summary_doc.pdf')
    file.save(filepath)

    try:
        import json
        summary_json = summarize_pdf(filepath)
        summary_data = json.loads(summary_json)
        return jsonify(summary_data)
    except Exception as e:
        return jsonify({"error": f"Failed to process file: {str(e)}"}), 500


# ------------------ DOCUMENT QUERY ------------------

@app.route('/upload_query_file', methods=['POST'])
def upload_query_file():
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400

    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'query_doc.pdf')
    file.save(filepath)

    return jsonify({"message": "File uploaded successfully"})


@app.route('/ask', methods=['POST'])
def ask():
    data = request.get_json()
    question = data.get("question")

    uploaded_file = os.path.join(app.config['UPLOAD_FOLDER'], 'query_doc.pdf')
    if not os.path.exists(uploaded_file):
        return jsonify({"answer": "⚠️ Please upload a document first."})

    answer = answer_query(question, uploaded_file)
    return jsonify({"answer": answer})


# ------------------ ENTITY EXTRACTION (OPTIONAL) ------------------

@app.route('/extract_entities', methods=['POST'])
def extract_entities_route():
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400

    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'ner_doc.pdf')
    file.save(filepath)

    result = extract_entities(filepath)
    return jsonify({"entities": result})
# ------------------ MAIN ------------------
if __name__ == '__main__':
    app.run(debug=True, port=5002)