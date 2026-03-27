from flask import Blueprint, request, jsonify, send_file, redirect
import os
from werkzeug.utils import secure_filename

from models.drafter import (
    CONTRACT_TYPES,
    generate_draft_from_text,
    generate_draft_from_fields,
    generate_contract_from_requirements,
    get_missing_required_fields,
)
from utils.docx_utils import create_docx_bytes
from utils.pdf_utils import create_pdf_bytes

bp = Blueprint('draft', __name__)


@bp.route('/draft/contract_types', methods=['GET'])
def contract_types():
    return jsonify({"contract_types": CONTRACT_TYPES})


@bp.route('/draft', methods=['GET', 'POST'])
def draft_page():
    if request.method == 'GET':
        return redirect('http://127.0.0.1:5000/dashboard', code=302)

    data = request.get_json() or {}
    contract_type = data.get('contract_type')
    fields = data.get('fields')

    try:
        if contract_type and isinstance(fields, dict):
            if contract_type not in CONTRACT_TYPES:
                return jsonify({"draft": "Unsupported contract type."}), 400

            cleaned_fields = {
                k: (str(v).strip() if v is not None else "")
                for k, v in fields.items()
            }

            missing_required_fields = get_missing_required_fields(contract_type, cleaned_fields)
            if missing_required_fields:
                return jsonify({
                    "error": "Please fill all required fields before generating the contract.",
                    "missing_fields": [f["name"] for f in missing_required_fields],
                    "missing_field_labels": [f["label"] for f in missing_required_fields],
                    "draft": "",
                }), 400

            # Generate using structured templates so user-provided values populate the contract
            try:
                draft = generate_draft_from_fields(contract_type, cleaned_fields)
            except Exception:
                # Fallback to text-based generation if structured generator fails
                context_lines = [f"{k.replace('_', ' ').title()}: {v}" for k, v in cleaned_fields.items() if v]
                context = "\n".join(context_lines)
                goal = f"Create a {contract_type} contract using the supplied fields"
                draft = generate_draft_from_text(context, goal=goal)
        else:
            return jsonify({"draft": "Please provide structured contract data."}), 400
    except Exception as e:
        draft = f"Draft generation failed: {str(e)}"

    return jsonify({"draft": draft})


@bp.route('/draft/download', methods=['POST'])
def download_draft():
    data = request.get_json() or {}
    text = data.get('draft') or data.get('text')
    title = data.get('title') or 'draft'
    if not text:
        return jsonify({"error": "No draft text provided."}), 400

    try:
        bio = create_docx_bytes(title, text)
        start = bio.getvalue()[:2]
        if start == b'PK':
            mimetype = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
            filename = f"{title.replace(' ','_')}.docx"
        else:
            mimetype = 'text/plain'
            filename = f"{title.replace(' ','_')}.txt"

        bio.seek(0)
        return send_file(bio, as_attachment=True, download_name=filename, mimetype=mimetype)
    except Exception as e:
        return jsonify({"error": f"Failed to produce file: {str(e)}"}), 500


@bp.route('/draft/generate_pdf', methods=['POST'])
def generate_pdf():
    """Generate an accurate contract PDF from requirements, structured fields, or raw draft text."""
    data = request.get_json() or {}

    # Priority: requirements -> structured fields + type -> raw draft text
    try:
        if 'requirements' in data and data.get('requirements'):
            requirements = data.get('requirements')
            result = generate_contract_from_requirements(requirements)
            if result.get('missing_required_fields'):
                return jsonify({
                    "error": "Missing required agreement details in requirements input.",
                    "contract_type": result.get('contract_type'),
                    "contract_name": result.get('contract_name'),
                    "missing_fields": [f["name"] for f in result.get('missing_required_fields', [])],
                    "missing_field_labels": [f["label"] for f in result.get('missing_required_fields', [])],
                }), 400
            title = result.get('contract_name') or result.get('contract_type') or 'contract'
            content = result.get('content')

        elif data.get('contract_type') and isinstance(data.get('fields'), dict):
            ctype = data.get('contract_type')
            fields = data.get('fields')
            content = generate_draft_from_fields(ctype, fields)
            title = ctype

        elif data.get('draft') or data.get('text'):
            content = data.get('draft') or data.get('text')
            title = data.get('title') or 'draft'

        else:
            return jsonify({"error": "Provide 'requirements' text, or 'contract_type' with 'fields', or raw 'draft' text."}), 400

        # Create PDF bytes
        bio = create_pdf_bytes(title, content)
        bio.seek(0)
        filename = f"{title.replace(' ', '_')}.pdf"
        return send_file(bio, as_attachment=True, download_name=filename, mimetype='application/pdf')

    except Exception as e:
        return jsonify({"error": f"Failed to generate PDF: {str(e)}"}), 500
