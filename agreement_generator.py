"""AI agreement generation using OpenAI with clause-aware prompting."""

import os

from clause_library import AGREEMENT_TYPE_LABELS
from prompt_builder import (
    build_legal_prompt,
    determine_required_clauses,
    enrich_payload_with_defaults,
)

try:
    from openai import OpenAI
except Exception:
    OpenAI = None


def _safe(value, fallback="Reasonable legal terms shall apply"):
    text = (value or "").strip()
    return text if text else fallback


def _fallback_agreement(payload, agreement_key, selected_clauses):
    agreement_type = AGREEMENT_TYPE_LABELS.get(agreement_key, payload.get("agreement_type", "Agreement"))
    party1 = _safe(payload.get("party1_name"), "Party 1")
    party2 = _safe(payload.get("party2_name"), "Party 2")
    notice = _safe(payload.get("notice_period"), "30 days")
    dispute_mode = _safe(payload.get("dispute_resolution"), "Arbitration")
    jurisdiction = _safe(payload.get("jurisdiction"), "India")
    confidentiality_survival = _safe(payload.get("confidentiality_survival"), "3 years after termination")
    non_compete_duration = _safe(payload.get("non_compete_duration"), "6 months")

    clause_lines = "\n".join([f"- {item}" for item in selected_clauses])

    return f"""{agreement_type.upper()}

Introduction
This Agreement is entered into effective from {_safe(payload.get('start_date'), 'the date of execution')} between {party1} and {party2}.

Parties
Party 1: {party1}
Party 2: {party2}

Definitions
For the purpose of this Agreement, relevant terms will have their ordinary legal meaning unless otherwise specified.

Purpose of Agreement
{_safe(payload.get('business_purpose'), 'To establish a lawful and commercially reasonable framework for the relationship between the parties.')}

Responsibilities of Parties
{_safe(payload.get('roles_responsibilities'), 'Each party shall perform its obligations in good faith, with reasonable care and skill, and in compliance with applicable laws and regulations.')}

Financial Terms
{_safe(payload.get('financial_terms'), 'Payments shall be made in lawful currency by bank transfer in accordance with invoicing and payment schedules applicable to this agreement.')}

Payment Terms
Payments shall be made on or before agreed due dates, subject to applicable withholding taxes and statutory deductions, if any.

Benefits
Where applicable, statutory and contractual benefits shall be provided in accordance with company policy and applicable law.

Confidentiality
Both parties shall keep confidential information secure and use it only for the purpose of this Agreement. Confidentiality obligations shall survive termination for {confidentiality_survival}.

Intellectual Property
Intellectual property ownership and usage rights shall be governed by the applicable clauses in this Agreement.

Non-Compete and Non-Solicitation
Where legally permissible, the restricted party shall not engage in directly competing activities or solicit key clients/employees for {non_compete_duration} after termination.

Termination
This Agreement may be terminated by either party with {notice} prior written notice, or immediately for material breach, fraud, misconduct, or violation of law.

Severance
If applicable, severance and final settlement shall be made in accordance with statutory requirements and agreed contractual terms.

Dispute Resolution
Any dispute shall first be attempted to be resolved amicably. If unresolved, the dispute shall be resolved through {dispute_mode} in accordance with applicable law.

Governing Law
This Agreement is governed by the laws of {jurisdiction}.

Entire Agreement
This Agreement constitutes the complete understanding between the parties and supersedes prior oral or written arrangements relating to its subject matter.

Additional Conditions
{_safe(payload.get('additional_conditions'), 'The parties shall reasonably cooperate, maintain lawful records, and comply with all mandatory legal requirements.')}

Selected Clauses
{clause_lines}

Signatures
Party 1 Signature: ____________________
Party 2 Signature: ____________________
Date: ____________________
"""


def generate_agreement(payload):
    payload = dict(payload or {})

    clause_result = determine_required_clauses(
        payload.get("agreement_type", ""),
        payload.get("business_purpose", ""),
    )
    agreement_key = clause_result["agreement_key"]
    enriched_payload = enrich_payload_with_defaults(payload, agreement_key)
    selected_clauses = clause_result["selected_clauses"]
    prompt = build_legal_prompt(enriched_payload, agreement_key, selected_clauses)

    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip()

    if not api_key or OpenAI is None:
        return {
            "agreement_text": _fallback_agreement(enriched_payload, agreement_key, selected_clauses),
            "selected_clauses": selected_clauses,
            "keyword_matches": clause_result["analysis"]["matched_keywords"],
            "used_model": "fallback-template",
            "note": "Set OPENAI_API_KEY to enable AI-generated legal drafting.",
        }

    client = OpenAI(api_key=api_key)
    response = client.chat.completions.create(
        model=model,
        temperature=0.2,
        messages=[
            {
                "role": "system",
                "content": "You are a legal drafting assistant. Produce structured, professional agreement drafts.",
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
    )

    agreement_text = response.choices[0].message.content.strip()

    return {
        "agreement_text": agreement_text,
        "selected_clauses": selected_clauses,
        "keyword_matches": clause_result["analysis"]["matched_keywords"],
        "used_model": model,
        "note": "AI generation successful.",
    }
