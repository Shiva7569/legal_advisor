"""Draft adapter that reuses the legal-contract-builder agreement engine."""

from models.agreement_generator import get_agreement_generator


DEFAULT_PROTECTION_LEVEL = 'enterprise'


def _normalize_payload(fields):
    payload = dict(fields or {})

    # Keep legacy form compatibility where aliases may still be posted.
    if not payload.get('disclosing_party') and payload.get('party1_name'):
        payload['disclosing_party'] = payload.get('party1_name')
    if not payload.get('receiving_party') and payload.get('party2_name'):
        payload['receiving_party'] = payload.get('party2_name')

    return payload


def generate_draft(agreement_type, fields):
    agreement_key = (agreement_type or '').strip().lower()
    payload = _normalize_payload(fields)

    generator = get_agreement_generator(agreement_key, DEFAULT_PROTECTION_LEVEL)
    draft_text = generator.generate(payload)

    # Required disclaimer for generated legal documents.
    disclaimer = (
        "\n\nIMPORTANT DISCLAIMER:\n"
        "This document is AI-generated for informational purposes only and does not "
        "constitute legal advice. Please have a qualified legal professional review "
        "this agreement before execution."
    )

    return f"{draft_text.rstrip()}{disclaimer}"
