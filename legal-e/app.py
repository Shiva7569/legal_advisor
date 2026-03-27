from flask import Flask, render_template, request, jsonify, session, redirect, url_for, send_file
import os
import json
import re
from datetime import datetime
from functools import wraps
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
from utils.extract_text import extract_text_from_file, extract_entities
from utils.docx_utils import create_docx_bytes
from utils.pdf_utils import create_pdf_bytes
from models.drafter import generate_draft_from_fields, get_missing_required_fields

# Heavy model imports are done lazily inside routes so the app can start
summarize_pdf = None
summarize_text_content = None
answer_query = None
generate_contract_from_requirements = None

# register draft blueprint
from draft import bp as draft_bp

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'legal-e-dev-secret-change-me')
app.config['UPLOAD_FOLDER'] = os.path.join(app.root_path, 'uploads')
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
USERS_FILE = os.path.join(app.root_path, 'users.json')

# Register blueprints
app.register_blueprint(draft_bp)


def _load_users():
    if not os.path.exists(USERS_FILE):
        return {}
    try:
        with open(USERS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return {}


def _save_users(users):
    with open(USERS_FILE, 'w', encoding='utf-8') as f:
        json.dump(users, f, indent=2)


def _is_valid_email(email):
    return re.match(r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$', email or '') is not None


def _password_requirements(password):
    if len(password) < 8:
        return "Password must be at least 8 characters long."
    if not re.search(r'[A-Z]', password):
        return "Password must include at least one uppercase letter."
    if not re.search(r'[a-z]', password):
        return "Password must include at least one lowercase letter."
    if not re.search(r'\d', password):
        return "Password must include at least one number."
    if not re.search(r'[^A-Za-z0-9]', password):
        return "Password must include at least one special character."
    return None


def login_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if not session.get('user_email'):
            return redirect(url_for('login_page'))
        return func(*args, **kwargs)
    return wrapper


@app.before_request
def _protect_routes():
    public_paths = {'/', '/login', '/register', '/forgot-password'}
    if request.path.startswith('/static') or request.path in public_paths:
        return None
    if request.path.startswith('/uploads'):
        return None
    if request.path == '/favicon.ico':
        return None
    if not session.get('user_email'):
        return redirect(url_for('login_page'))
    return None


@app.route('/login', methods=['GET', 'POST'])
def login_page():
    if session.get('user_email'):
        return redirect(url_for('index'))

    error = None
    success = request.args.get('success')
    if request.method == 'POST':
        email = (request.form.get('email') or '').strip().lower()
        password = request.form.get('password') or ''

        if not email or not password:
            error = "Email and password are required."
        elif not _is_valid_email(email):
            error = "Please enter a valid email format."
        else:
            users = _load_users()
            user = users.get(email)
            if not user or not check_password_hash(user.get('password_hash', ''), password):
                error = "Invalid email or password."
            else:
                session['user_email'] = email
                session['username'] = user.get('username')
                return redirect(url_for('index'))

    return render_template('login.html', error=error, success=success)


@app.route('/register', methods=['GET', 'POST'])
def register_page():
    if session.get('user_email'):
        return redirect(url_for('index'))

    error = None
    if request.method == 'POST':
        username = (request.form.get('username') or '').strip()
        email = (request.form.get('email') or '').strip().lower()
        password = request.form.get('password') or ''
        confirm_password = request.form.get('confirm_password') or ''

        if not username or not email or not password or not confirm_password:
            error = "All fields are required."
        elif not _is_valid_email(email):
            error = "Please enter a valid email format."
        elif password != confirm_password:
            error = "Password and confirmation password must match."
        else:
            pass_error = _password_requirements(password)
            if pass_error:
                error = pass_error
            else:
                users = _load_users()
                if email in users:
                    error = "An account with this email already exists."
                else:
                    users[email] = {
                        'username': username,
                        'email': email,
                        'password_hash': generate_password_hash(password)
                    }
                    _save_users(users)
                    return redirect(url_for('login_page', success='Registration successful. Please sign in.'))

    return render_template('register.html', error=error)


@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password_page():
    if session.get('user_email'):
        return redirect(url_for('index'))

    error = None
    success = None
    if request.method == 'POST':
        email = (request.form.get('email') or '').strip().lower()
        new_password = request.form.get('new_password') or ''
        confirm_password = request.form.get('confirm_password') or ''

        if not email or not new_password or not confirm_password:
            error = "All fields are required."
        elif not _is_valid_email(email):
            error = "Please enter a valid email format."
        elif new_password != confirm_password:
            error = "Password and confirmation password must match."
        else:
            pass_error = _password_requirements(new_password)
            if pass_error:
                error = pass_error
            else:
                users = _load_users()
                if email not in users:
                    error = "No account found with this email."
                else:
                    users[email]['password_hash'] = generate_password_hash(new_password)
                    _save_users(users)
                    success = "Password updated successfully. You can now sign in."

    return render_template('forgot_password.html', error=error, success=success)


@app.route('/logout', methods=['GET'])
def logout():
    session.clear()
    return redirect(url_for('login_page'))

# -------------------- ROUTES --------------------

@app.route('/')
def index():
    return render_template(
        'index.html',
        username=session.get('username'),
        is_authenticated=bool(session.get('user_email')),
        auth_required=(request.args.get('auth') == 'required')
    )

@app.route('/summarization')
@login_required
def summarization_page():
    return render_template('summarization.html')

@app.route('/document_query')
@login_required
def query_page():
    return render_template('document_query.html')


@app.route('/dashboard')
@login_required
def draft_dashboard_page():
    return render_template('dashboard.html')


@app.route('/employment')
@login_required
def employment_page():
    return render_template('employment_agreement.html')


@app.route('/nda')
@login_required
def nda_page():
    return render_template('nda_agreement.html')


@app.route('/service')
@login_required
def service_page():
    return render_template('service_agreement.html')


@app.route('/lease')
@login_required
def lease_page():
    return render_template('lease_agreement.html')


@app.route('/partnership')
@login_required
def partnership_page():
    return render_template('partnership_agreement.html')


@app.route('/purchase')
@login_required
def purchase_page():
    return render_template('purchase_agreement.html')


def _generate_agreement_api(contract_type):
    data = request.get_json() or {}
    cleaned = {k: (v.strip() if isinstance(v, str) else v) for k, v in data.items()}

    def normalize_contract_fields(ctype, payload):
        mapped = dict(payload)

        if ctype == 'employment':
            mapped['job_title'] = mapped.get('job_title') or mapped.get('position') or ''
            mapped['working_hours'] = mapped.get('working_hours') or mapped.get('work_hours') or ''
            mapped['salary_frequency'] = mapped.get('salary_frequency') or 'monthly'
            mapped['work_location'] = mapped.get('work_location') or mapped.get('employment_place') or mapped.get('jurisdiction') or ''
            mapped['notice_period'] = mapped.get('notice_period') or mapped.get('notice_period_days') or ''
            mapped['governing_law'] = mapped.get('governing_law') or mapped.get('jurisdiction') or ''

        elif ctype == 'nda':
            mapped['party_a'] = mapped.get('party_a') or mapped.get('disclosing_party') or ''
            mapped['party_b'] = mapped.get('party_b') or mapped.get('receiving_party') or ''
            mapped['agreement_date'] = mapped.get('agreement_date') or mapped.get('effective_date') or ''
            mapped['confidential_information_definition'] = mapped.get('confidential_information_definition') or mapped.get('confidential_info') or ''
            mapped['governing_law'] = mapped.get('governing_law') or mapped.get('jurisdiction') or ''

        elif ctype == 'service':
            mapped['service_provider'] = mapped.get('service_provider') or mapped.get('provider_name') or ''
            mapped['governing_law'] = mapped.get('governing_law') or mapped.get('jurisdiction') or ''

        elif ctype == 'lease':
            mapped['property_type'] = mapped.get('property_type') or mapped.get('lease_type') or ''
            mapped['lease_type'] = mapped.get('lease_type') or mapped.get('property_type') or ''
            mapped['lease_start_date'] = mapped.get('lease_start_date') or mapped.get('start_date') or ''
            mapped['lease_end_date'] = mapped.get('lease_end_date') or mapped.get('end_date') or ''
            mapped['rent_amount'] = mapped.get('rent_amount') or mapped.get('monthly_rent') or ''
            mapped['payment_mode'] = mapped.get('payment_mode') or mapped.get('payment_method') or ''
            mapped['payment_due_date'] = mapped.get('payment_due_date') or '5'
            mapped['late_payment_penalty'] = mapped.get('late_payment_penalty') or mapped.get('late_fee') or ''
            mapped['governing_law'] = mapped.get('governing_law') or mapped.get('jurisdiction') or ''

        elif ctype == 'partnership':
            mapped['partner_1_name'] = mapped.get('partner_1_name') or mapped.get('partner1_name') or ''
            mapped['partner_2_name'] = mapped.get('partner_2_name') or mapped.get('partner2_name') or ''
            mapped['business_address'] = mapped.get('business_address') or mapped.get('registered_address') or mapped.get('address') or ''
            mapped['capital_partner_1'] = mapped.get('capital_partner_1') or mapped.get('capital_contribution1') or ''
            mapped['capital_partner_2'] = mapped.get('capital_partner_2') or mapped.get('capital_contribution2') or ''
            mapped['profit_ratio_partner_1'] = mapped.get('profit_ratio_partner_1') or mapped.get('profit_sharing1') or ''
            mapped['profit_ratio_partner_2'] = mapped.get('profit_ratio_partner_2') or mapped.get('profit_sharing2') or ''
            mapped['profit_distribution_frequency'] = mapped.get('profit_distribution_frequency') or mapped.get('distribution_frequency') or ''
            mapped['roles_partner_1'] = mapped.get('roles_partner_1') or mapped.get('roles_responsibilities') or ''
            mapped['roles_partner_2'] = mapped.get('roles_partner_2') or mapped.get('roles_responsibilities') or ''
            mapped['bank_account_signing_authority'] = mapped.get('bank_account_signing_authority') or mapped.get('signing_authority') or ''
            mapped['start_date'] = mapped.get('start_date') or datetime.now().strftime('%Y-%m-%d')
            mapped['notice_method'] = mapped.get('notice_method') or mapped.get('communication_method') or ''
            mapped['governing_law'] = mapped.get('governing_law') or mapped.get('jurisdiction') or ''

        elif ctype == 'purchase':
            mapped['property_address'] = mapped.get('property_address') or mapped.get('item_description') or ''
            mapped['purchase_price'] = mapped.get('purchase_price') or mapped.get('price') or ''
            mapped['closing_date'] = mapped.get('closing_date') or mapped.get('delivery_date') or ''
            mapped['earnest_money'] = mapped.get('earnest_money') or mapped.get('deposit_amount') or ''
            mapped['payment_terms'] = mapped.get('payment_terms') or mapped.get('payment_method') or ''
            mapped['bank_payment_details'] = mapped.get('bank_payment_details') or mapped.get('beneficiary_details') or ''
            mapped['arbitration_jurisdiction'] = mapped.get('arbitration_jurisdiction') or mapped.get('jurisdiction_details') or ''
            mapped['warranty'] = mapped.get('warranty') or mapped.get('seller_representations') or ''
            mapped['warranty_period'] = mapped.get('warranty_period') or ''
            mapped['refund_policy'] = mapped.get('refund_policy') or mapped.get('cancellation_conditions') or ''
            mapped['late_penalty'] = mapped.get('late_penalty') or mapped.get('late_delivery_penalty') or ''
            mapped['inspection_clause'] = mapped.get('inspection_clause') or mapped.get('acceptance_criteria') or ''
            mapped['closing_costs_allocation'] = mapped.get('closing_costs_allocation') or mapped.get('closing_costs') or ''
            mapped['failed_title_exam_consequences'] = mapped.get('failed_title_exam_consequences') or mapped.get('title_failure_consequences') or ''
            mapped['financing_contingency_procedure'] = mapped.get('financing_contingency_procedure') or mapped.get('financing_procedure') or mapped.get('financing_contingency') or ''
            mapped['liability_terms'] = mapped.get('liability_terms') or mapped.get('indemnity_terms') or ''
            mapped['price'] = mapped.get('price') or mapped.get('purchase_price') or ''
            mapped['delivery_date'] = mapped.get('delivery_date') or mapped.get('closing_date') or ''
            mapped['governing_law'] = mapped.get('governing_law') or mapped.get('jurisdiction') or ''

        return mapped

    cleaned = normalize_contract_fields(contract_type, cleaned)

    missing = get_missing_required_fields(contract_type, cleaned)
    if missing:
        field_errors = {f.get('name'): [f"{f.get('label')} is required"] for f in missing if f.get('name')}
        return jsonify({
            'success': False,
            'errors': [f"{f.get('label')} is required" for f in missing],
            'field_errors': field_errors,
        }), 400

    if contract_type == 'lease':
        lease_errors = {}

        property_type = str(cleaned.get('property_type', '')).strip().lower()
        lease_type = str(cleaned.get('lease_type', '')).strip().lower()
        if property_type and lease_type and property_type != lease_type:
            lease_errors['property_type'] = ['Property type must match lease type (Residential/Commercial).']
            lease_errors['lease_type'] = ['Lease type must match property type (Residential/Commercial).']

        start_raw = str(cleaned.get('lease_start_date', '')).strip()
        end_raw = str(cleaned.get('lease_end_date', '')).strip()
        try:
            start_dt = datetime.strptime(start_raw, '%Y-%m-%d')
            end_dt = datetime.strptime(end_raw, '%Y-%m-%d')
            duration_days = (end_dt - start_dt).days
            if duration_days < 180:
                lease_errors['lease_end_date'] = ['Lease duration must be at least 6 months.']
        except Exception:
            lease_errors['lease_start_date'] = ['Lease dates must be in YYYY-MM-DD format.']

        governing_law = str(cleaned.get('governing_law', '')).strip()
        if ',' not in governing_law:
            lease_errors['governing_law'] = ['Governing law must be in "State, Country" format.']

        if lease_errors:
            all_errors = [msg for messages in lease_errors.values() for msg in messages]
            return jsonify({
                'success': False,
                'errors': all_errors,
                'field_errors': lease_errors,
            }), 400

    try:
        agreement = generate_draft_from_fields(contract_type, cleaned)
        return jsonify({
            'success': True,
            'agreement': agreement,
            'type': contract_type,
            'protection_level': 'enterprise',
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/employment/generate', methods=['POST'])
@login_required
def api_generate_employment():
    return _generate_agreement_api('employment')


@app.route('/api/nda/generate', methods=['POST'])
@login_required
def api_generate_nda():
    return _generate_agreement_api('nda')


@app.route('/api/service/generate', methods=['POST'])
@login_required
def api_generate_service():
    return _generate_agreement_api('service')


@app.route('/api/lease/generate', methods=['POST'])
@login_required
def api_generate_lease():
    return _generate_agreement_api('lease')


@app.route('/api/partnership/generate', methods=['POST'])
@login_required
def api_generate_partnership():
    return _generate_agreement_api('partnership')


@app.route('/api/purchase/generate', methods=['POST'])
@login_required
def api_generate_purchase():
    return _generate_agreement_api('purchase')


@app.route('/api/export', methods=['POST'])
@login_required
def api_export_agreement():
    data = request.get_json() or {}
    agreement_text = (data.get('agreement') or '').strip()
    export_format = (data.get('format') or 'docx').lower()
    agreement_type = (data.get('type') or 'agreement').strip() or 'agreement'

    if not agreement_text:
        return jsonify({'success': False, 'error': 'No agreement text provided'}), 400

    try:
        if export_format == 'pdf':
            bio = create_pdf_bytes(agreement_type, agreement_text)
            mime = 'application/pdf'
            filename = f"{agreement_type}.pdf"
        else:
            bio = create_docx_bytes(agreement_type, agreement_text)
            mime = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
            filename = f"{agreement_type}.docx"

        bio.seek(0)
        return send_file(bio, as_attachment=True, download_name=filename, mimetype=mime)
    except Exception as e:
        return jsonify({'success': False, 'error': f'Export failed: {str(e)}'}), 500


@app.route('/api/agreement-types', methods=['GET'])
@login_required
def api_agreement_types():
    """Compatibility route for older clients/docs expecting /api/agreement-types."""
    from models.drafter import CONTRACT_TYPES
    return jsonify({"agreement_types": CONTRACT_TYPES})




# ------------------ SUMMARIZATION ------------------

@app.route('/upload', methods=['POST'])
@login_required
def upload_file():
    try:
        if 'file' not in request.files:
            return jsonify({"error": "No file part"}), 400

        file = request.files['file']
        if file.filename == '':
            return jsonify({"error": "No selected file"}), 400

        filename = secure_filename(file.filename)
        ext = os.path.splitext(filename)[1].lower()
        if ext not in {'.pdf', '.docx'}:
            return jsonify({"error": "Unsupported file format. Please upload PDF or DOCX."}), 400

        filepath = os.path.join(app.config['UPLOAD_FOLDER'], f'summary_doc{ext}')
        file.save(filepath)

        if not os.path.exists(filepath):
            return jsonify({"error": "Uploaded file could not be saved. Please try again."}), 500

        # Extract text from uploaded file
        text, extract_error = extract_text_from_file(filepath)
        if extract_error:
            return jsonify({"error": extract_error}), 400

        # Perform summarization (lazy import)
        global summarize_text_content
        if summarize_text_content is None:
            try:
                from models.summarizer import summarize_text_payload as _summarize_payload
                summarize_text_content = _summarize_payload
            except Exception:
                from models.summarizer import summarize_text as _summarize_text
                summarize_text_content = _summarize_text

        summary_result = summarize_text_content(text)

        if isinstance(summary_result, dict):
            if summary_result.get("error"):
                return jsonify({"error": summary_result.get("error")}), 400
            if "summary" not in summary_result:
                summary_result["summary"] = summary_result.get("full_summary", "")
            return jsonify(summary_result)

        return jsonify({"summary": summary_result})
    except Exception as e:
        return jsonify({"error": f"Error generating summary: {str(e)}"}), 500


# ------------------ DOCUMENT QUERY ------------------

@app.route('/upload_query_file', methods=['POST'])
@login_required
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
@login_required
def ask():
    data = request.get_json()
    question = data.get("question")

    uploaded_file = os.path.join(app.config['UPLOAD_FOLDER'], 'query_doc.pdf')
    if not os.path.exists(uploaded_file):
        return jsonify({"answer": "⚠️ Please upload a document first."})

    try:
        global answer_query
        if answer_query is None:
            from models.query_model import answer_query as _answer_query
            answer_query = _answer_query
        answer = answer_query(question, uploaded_file)
    except Exception as e:
        return jsonify({"answer": f"Querying unavailable: {str(e)}"})
    return jsonify({"answer": answer})


@app.route('/extract_entities', methods=['POST'])
@login_required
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


# ------------------ REQUIREMENTS-BASED CONTRACT GENERATION ------------------

@app.route('/generate_contract_from_requirements', methods=['POST'])
@login_required
def generate_contract_from_requirements_route():
    """Generate a contract based on user requirements."""
    try:
        data = request.get_json()
        requirements = data.get("requirements", "").strip()
        
        if not requirements:
            return jsonify({"error": "Please provide contract requirements"}), 400
        
        # Generate contract from requirements (lazy import)
        try:
            global generate_contract_from_requirements
            if generate_contract_from_requirements is None:
                from models.drafter import generate_contract_from_requirements as _gen
                generate_contract_from_requirements = _gen
            result = generate_contract_from_requirements(requirements)
        except Exception as e:
            return jsonify({"error": f"Contract generation unavailable: {str(e)}"}), 500

        if result.get("missing_required_fields"):
            return jsonify({
                "error": "Missing required agreement details. Please provide all required fields for the detected contract type.",
                "contract_type": result.get("contract_type"),
                "contract_name": result.get("contract_name"),
                "missing_fields": [f["name"] for f in result.get("missing_required_fields", [])],
                "missing_field_labels": [f["label"] for f in result.get("missing_required_fields", [])],
            }), 400
        
        return jsonify({
            "success": True,
            "contract_type": result['contract_type'],
            "contract_name": result['contract_name'],
            "fields": result['fields'],
            "content": result['content']
        }), 200
    except Exception as e:
        return jsonify({"error": f"Error generating contract: {str(e)}"}), 500


# ------------------ MAIN ------------------

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
