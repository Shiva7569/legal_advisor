"""Prompt generation and requirement analysis for legal agreements."""

import re

from clause_library import (
    AGREEMENT_CLAUSE_LIBRARY,
    PURPOSE_KEYWORD_CLAUSES,
    AGREEMENT_SECTION_REQUIREMENTS,
    GLOBAL_DEFAULTS,
    AGREEMENT_DEFAULTS,
)


def normalize_agreement_type(agreement_type):
    raw = (agreement_type or "").strip().lower()
    mapping = {
        "employment": "employment",
        "employment agreement": "employment",
        "lease": "lease",
        "lease agreement": "lease",
        "lease": "lease",
        "nda": "nda",
        "non disclosure agreement": "nda",
        "non-disclosure agreement": "nda",
        "partnership": "partnership",
        "partnership agreement": "partnership",
        "purchase": "purchase",
        "purchase agreement": "purchase",
        "service": "service",
        "service agreement": "service",
    }
    return mapping.get(raw, raw)


def extract_details_from_description(user_description):
    text = (user_description or "").strip()
    if not text:
        return {}

    lower_text = text.lower()
    extracted = {}

    # Infer agreement type from plain-language description.
    type_keywords = {
        "employment": ["employment", "employee", "employer", "job", "salary"],
        "lease": ["lease", "rent", "tenant", "landlord", "property"],
        "nda": ["nda", "non-disclosure", "confidential", "confidentiality"],
        "partnership": ["partnership", "partners", "profit sharing", "capital contribution"],
        "purchase": ["purchase", "buyer", "seller", "goods", "property purchase"],
        "service": ["service", "provider", "client", "scope of services", "service fee"],
    }

    for agreement_key, keywords in type_keywords.items():
        if any(keyword in lower_text for keyword in keywords):
            extracted["agreement_type"] = agreement_key
            break

    patterns = {
        "party1_name": [
            r"party\s*1\s*[:\-]\s*(.+)",
            r"employer\s*(?:name)?\s*[:\-]\s*(.+)",
            r"company\s*(?:name)?\s*[:\-]\s*(.+)",
        ],
        "party2_name": [
            r"party\s*2\s*[:\-]\s*(.+)",
            r"employee\s*(?:name)?\s*[:\-]\s*(.+)",
        ],
        "business_purpose": [r"business\s*purpose\s*[:\-]\s*(.+)"],
        "roles_responsibilities": [
            r"roles?\s*(?:and|&)\s*responsibilities\s*[:\-]\s*(.+)",
            r"responsibilities\s*[:\-]\s*(.+)",
        ],
        "financial_terms": [
            r"financial\s*terms\s*[:\-]\s*(.+)",
            r"salary\s*[:\-]\s*(.+)",
            r"rent\s*[:\-]\s*(.+)",
            r"service\s*fee\s*[:\-]\s*(.+)",
        ],
        "start_date": [r"start\s*date\s*[:\-]\s*(.+)"],
        "duration_end_date": [
            r"duration\s*[:\-]\s*(.+)",
            r"term\s*[:\-]\s*(.+)",
        ],
        "jurisdiction": [r"jurisdiction\s*[:\-]\s*(.+)"],
        "additional_conditions": [
            r"additional\s*(?:terms|conditions)\s*[:\-]\s*(.+)",
            r"benefits\s*[:\-]\s*(.+)",
        ],
    }

    for target_key, pattern_list in patterns.items():
        for pattern in pattern_list:
            match = re.search(pattern, text, flags=re.IGNORECASE)
            if match:
                extracted[target_key] = match.group(1).strip().rstrip(".")
                break

    return extracted


def analyze_business_purpose(business_purpose):
    purpose = (business_purpose or "").lower()
    matched_keywords = []
    extra_clauses = []

    for keyword, clauses in PURPOSE_KEYWORD_CLAUSES.items():
        if keyword in purpose:
            matched_keywords.append(keyword)
            extra_clauses.extend(clauses)

    unique_clauses = list(dict.fromkeys(extra_clauses))
    return {
        "matched_keywords": matched_keywords,
        "extra_clauses": unique_clauses,
    }


def determine_required_clauses(agreement_type, business_purpose):
    agreement_key = normalize_agreement_type(agreement_type)
    base_clauses = AGREEMENT_CLAUSE_LIBRARY.get(agreement_key, [])
    analysis = analyze_business_purpose(business_purpose)

    selected_clauses = list(dict.fromkeys(base_clauses + analysis["extra_clauses"]))
    return {
        "agreement_key": agreement_key,
        "selected_clauses": selected_clauses,
        "analysis": analysis,
    }


def enrich_payload_with_defaults(payload, agreement_key):
    data = dict(payload or {})

    for field, default_value in GLOBAL_DEFAULTS.items():
        if not str(data.get(field, "")).strip():
            data[field] = default_value

    type_defaults = AGREEMENT_DEFAULTS.get(agreement_key, {})
    for field, default_value in type_defaults.items():
        if not str(data.get(field, "")).strip():
            data[field] = default_value

    if not str(data.get("agreement_type", "")).strip():
        data["agreement_type"] = agreement_key.title()

    return data


def build_legal_prompt(payload, agreement_key, selected_clauses):
    agreement_type = payload.get("agreement_type", "Agreement")
    required_sections = AGREEMENT_SECTION_REQUIREMENTS.get(
        agreement_key,
        [
            "Agreement Title",
            "Introduction",
            "Parties",
            "Definitions",
            "Purpose of Agreement",
            "Responsibilities of Parties",
            "Financial Terms",
            "Confidentiality",
            "Termination",
            "Dispute Resolution",
            "Governing Law",
            "Entire Agreement",
            "Signatures",
        ],
    )

    excluded_keys = {
        "agreement_type",
        "party1_name",
        "party2_name",
        "business_purpose",
        "roles_responsibilities",
        "financial_terms",
        "start_date",
        "duration_end_date",
        "jurisdiction",
        "additional_conditions",
        "notice_period",
        "dispute_resolution",
        "confidentiality_survival",
        "non_compete_duration",
    }

    dynamic_details = []
    for key, value in payload.items():
        if key in excluded_keys:
            continue
        if not str(value).strip():
            continue
        label = key.replace("_", " ").title()
        dynamic_details.append(f"- {label}: {value}")

    dynamic_details_text = "\n".join(dynamic_details) if dynamic_details else "- None provided"

    prompt = f"""
You are an expert AI Legal Document Generator.
Generate a complete, professionally written and legally structured {agreement_type} based on the provided details.

Party 1: {payload.get('party1_name', '')}
Party 2: {payload.get('party2_name', '')}
Business Purpose: {payload.get('business_purpose', '')}
Roles and Responsibilities: {payload.get('roles_responsibilities', '')}
Financial Terms: {payload.get('financial_terms', '')}
Agreement Start Date: {payload.get('start_date', '')}
Agreement Duration or End Date: {payload.get('duration_end_date', '')}
Jurisdiction: {payload.get('jurisdiction', '')}
Additional Conditions: {payload.get('additional_conditions', '')}
Notice Period: {payload.get('notice_period', '')}
Dispute Resolution: {payload.get('dispute_resolution', '')}
Confidentiality Survival: {payload.get('confidentiality_survival', '')}
Non-Compete Duration: {payload.get('non_compete_duration', '')}

Agreement-Type Specific Inputs:
{dynamic_details_text}

Required legal clauses to include:
- """ + "\n- ".join(selected_clauses) + """

Output requirements:
1. Use formal legal language and professional contract drafting style.
2. Include clearly labeled sections and ensure logical flow.
3. Include these sections in order:
    - """ + "\n   - ".join(required_sections) + """
4. Use plain text formatting suitable for DOCX export.
5. Do not include markdown fences.
6. Do not leave blanks or placeholders such as "Not specified".
7. If details are missing, use reasonable legal defaults (for example: Notice Period 30 days, Dispute Resolution Arbitration, Governing Law India, Non-Compete 6 months where applicable, Confidentiality 2 years after termination).
8. Ensure the agreement is review-ready and export-ready.
""".strip()

    return prompt
