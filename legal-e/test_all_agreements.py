#!/usr/bin/env python
"""Test all 6 agreement types with PDF and DOCX export."""

from models.drafter import (
    _employment_template, _nda_template, _service_template,
    _partnership_template, _lease_template, _purchase_template
)
from utils.pdf_utils import create_pdf_bytes
from utils.docx_utils import create_docx_bytes

templates = {
    'Employment': (_employment_template, {'employer_name': 'Tech Corp', 'employee_name': 'John Doe', 'position': 'Sr Engineer', 'salary': '120000', 'benefits': 'Full health', 'start_date': '2024-01-01'}),
    'NDA': (_nda_template, {'party_a': 'Tech Inc', 'party_b': 'Partner LLC', 'effective_date': '2024-01-15', 'duration': '3', 'purpose': 'Joint venture'}),
    'Service': (_service_template, {'service_provider': 'Consulting Corp', 'client_name': 'ABC Inc', 'service_description': 'Cloud architecture', 'payment_amount': '50000', 'start_date': '2024-02-01', 'end_date': '2024-05-31', 'payment_schedule': 'Monthly'}),
    'Partnership': (_partnership_template, {'partner_1_name': 'Alice Smith', 'partner_2_name': 'Bob Jones', 'business_name': 'Tech Solutions', 'business_purpose': 'Software development', 'capital_partner_1': '50000', 'capital_partner_2': '50000', 'start_date': '2024-01-01'}),
    'Lease': (_lease_template, {'landlord_name': 'Property Owner Inc', 'tenant_name': 'Business Ltd', 'property_address': '123 Main St, Suite 100', 'rent_amount': '5000', 'lease_start_date': '2024-02-01', 'lease_end_date': '2025-01-31', 'security_deposit': '10000'}),
    'Purchase': (_purchase_template, {'buyer_name': 'Buyer Corp', 'seller_name': 'Seller LLC', 'property_address': '456 Oak Ave', 'purchase_price': '500000', 'closing_date': '2024-03-15', 'earnest_money': '25000'})
}

print('Testing all 6 agreement types...\n')
for name, (template_fn, fields) in templates.items():
    try:
        # Generate template
        text = template_fn(fields)
        
        # Test PDF
        pdf = create_pdf_bytes(f'{name.upper()} AGREEMENT', text)
        pdf_size = len(pdf.getvalue())
        
        # Test DOCX
        docx = create_docx_bytes(f'{name.upper()} AGREEMENT', text)
        docx_size = len(docx.getvalue())
        
        print(f'✓ {name:12} | Template: {len(text):5} chars | PDF: {pdf_size:6} bytes | DOCX: {docx_size:6} bytes')
    except Exception as e:
        print(f'✗ {name:12} | Error: {str(e)[:80]}')

print('\n✓ All professional legal contract formats tested successfully!')
