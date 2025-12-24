from flask import Blueprint, render_template, request, jsonify, send_file
import os
from werkzeug.utils import secure_filename

from models.drafter import generate_draft_from_text
from utils.docx_utils import create_docx_bytes

bp = Blueprint('draft', __name__)


@bp.route('/draft', methods=['GET', 'POST'])
def draft_page():
    if request.method == 'GET':
        return render_template('draft.html')

    data = request.get_json() or {}
    prompt = data.get('prompt')
    contract_type = data.get('contract_type')
    fields = data.get('fields')

    try:
        if prompt:
            draft = generate_draft_from_text(prompt)
        elif contract_type and isinstance(fields, dict):
            context_lines = [f"{k.replace('_', ' ').title()}: {v}" for k, v in fields.items()]
            context = "\n".join(context_lines)
            goal = f"Create a {contract_type} contract using the supplied fields"
            draft = generate_draft_from_text(context, goal=goal)
        else:
            return jsonify({"draft": "Please provide a prompt or structured contract data."}), 400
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
