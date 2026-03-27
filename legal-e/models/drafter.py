import os
import re
from typing import Optional

# Try to use Google Generative AI via langchain if available
try:
    from langchain_google_genai import GoogleGenerativeAI
    from langchain_core.prompts import PromptTemplate
    os.environ.setdefault("GOOGLE_API_KEY", "")
    _prompt = PromptTemplate.from_template(
        """
You are an expert legal drafter. Create a professional, detailed contract based on the context provided.

Context:
{context}

Contract Goal: {goal}

Create a complete, realistic contract with proper headings, numbered sections, legal language, and all necessary clauses. 
Include definitions, terms and conditions, obligations, liability, and signatures sections where appropriate.
Make it between 600-1200 words and professionally formatted.
"""
    )
    _llm = GoogleGenerativeAI(model="gemini-1.5-flash-latest", temperature=0.2)
    _USE_REMOTE = True
except Exception:
    _llm = None
    _prompt = None
    _USE_REMOTE = False

# Contract type definitions with required and optional fields per user specification
CONTRACT_TYPES = {
    'employment': {
        'name': 'Employment Agreement',
        'fields': [
            # Required Fields
            {'name': 'employer_name', 'label': 'Employer Name', 'placeholder': 'e.g., XYZ Corporation', 'required': True},
            {'name': 'employee_name', 'label': 'Employee Name', 'placeholder': 'e.g., John Doe', 'required': True},
            {'name': 'job_title', 'label': 'Job Title', 'placeholder': 'e.g., Senior Software Engineer', 'required': True},
            {'name': 'start_date', 'label': 'Start Date', 'placeholder': 'e.g., 2025-02-01', 'required': True},
            {'name': 'salary', 'label': 'Salary (number > 0)', 'placeholder': 'e.g., 150000', 'required': True, 'input_type': 'number'},
            {'name': 'salary_frequency', 'label': 'Salary Frequency', 'placeholder': 'Select frequency', 'required': True, 'input_type': 'select', 'options': ['monthly', 'weekly']},
            {'name': 'work_location', 'label': 'Work Location', 'placeholder': 'e.g., New York, NY', 'required': True},
            {'name': 'working_hours', 'label': 'Working Hours', 'placeholder': 'e.g., 40 hours/week', 'required': True},
            {'name': 'employment_type', 'label': 'Employment Type', 'placeholder': 'Select type', 'required': True, 'input_type': 'select', 'options': ['permanent', 'contract']},
            {'name': 'notice_period', 'label': 'Notice Period', 'placeholder': 'e.g., 30 days', 'required': True},
            {'name': 'governing_law', 'label': 'Governing Law', 'placeholder': 'e.g., State of California', 'required': True},
            # Optional Fields
            {'name': 'probation_period', 'label': 'Probation Period', 'placeholder': 'e.g., 3 months', 'required': False},
            {'name': 'bonus', 'label': 'Bonus', 'placeholder': 'e.g., 10000', 'required': False},
            {'name': 'leave_policy', 'label': 'Leave Policy', 'placeholder': 'Details of leave entitlements', 'required': False, 'input_type': 'textarea'},
            {'name': 'benefits', 'label': 'Benefits', 'placeholder': 'e.g., Health insurance, 401k, paid time off', 'required': False, 'input_type': 'textarea'},
            {'name': 'termination_conditions', 'label': 'Termination Conditions', 'placeholder': 'Conditions under which employment can be terminated', 'required': False, 'input_type': 'textarea'},
        ]
    },
    'lease': {
        'name': 'Lease Agreement',
        'fields': [
            # Required Fields
            {'name': 'landlord_name', 'label': 'Landlord Name', 'placeholder': 'e.g., Property Holdings LLC', 'required': True},
            {'name': 'tenant_name', 'label': 'Tenant Name', 'placeholder': 'e.g., ABC Trading Company', 'required': True},
            {'name': 'property_address', 'label': 'Property Address', 'placeholder': 'e.g., 123 Business St, Suite 400', 'required': True, 'input_type': 'textarea'},
            {'name': 'property_type', 'label': 'Property Type', 'placeholder': 'Residential or Commercial', 'required': True, 'input_type': 'select', 'options': ['Residential', 'Commercial']},
            {'name': 'lease_type', 'label': 'Lease Type', 'placeholder': 'Residential or Commercial', 'required': True, 'input_type': 'select', 'options': ['Residential', 'Commercial']},
            {'name': 'lease_start_date', 'label': 'Lease Start Date', 'placeholder': 'e.g., 2025-03-01', 'required': True},
            {'name': 'lease_end_date', 'label': 'Lease End Date (must be > start date)', 'placeholder': 'e.g., 2028-02-28', 'required': True},
            {'name': 'rent_amount', 'label': 'Rent Amount (number)', 'placeholder': 'e.g., 5000', 'required': True, 'input_type': 'number'},
            {'name': 'payment_mode', 'label': 'Payment Mode', 'placeholder': 'e.g., Bank Transfer, Cheque, UPI', 'required': True},
            {'name': 'payment_due_date', 'label': 'Payment Due Date (1-31)', 'placeholder': 'e.g., 5', 'required': True, 'input_type': 'number'},
            {'name': 'security_deposit', 'label': 'Security Deposit (number)', 'placeholder': 'e.g., 10000', 'required': True, 'input_type': 'number'},
            {'name': 'governing_law', 'label': 'Governing Law', 'placeholder': 'e.g., State of New York', 'required': True},
            # Optional Fields
            {'name': 'maintenance_responsibility', 'label': 'Maintenance Responsibility', 'placeholder': 'Who handles maintenance', 'required': False, 'input_type': 'textarea'},
            {'name': 'rent_increase_terms', 'label': 'Rent Increase Terms', 'placeholder': 'e.g., 3% annually', 'required': False},
            {'name': 'late_payment_penalty', 'label': 'Late Payment Penalty / Interest Rate', 'placeholder': 'e.g., 2% per month on overdue rent', 'required': False},
            {'name': 'late_fee', 'label': 'Late Fee', 'placeholder': 'e.g., 5% of monthly rent', 'required': False},
            {'name': 'utility_charges', 'label': 'Utility Charges', 'placeholder': 'Details of utility responsibility', 'required': False, 'input_type': 'textarea'},
            {'name': 'termination_conditions', 'label': 'Termination Conditions', 'placeholder': 'Conditions for lease termination', 'required': False, 'input_type': 'textarea'},
        ]
    },
    'nda': {
        'name': 'Non-Disclosure Agreement (NDA)',
        'fields': [
            # Required Fields
            {'name': 'party_a', 'label': 'Party A Name', 'placeholder': 'e.g., Acme Corp', 'required': True},
            {'name': 'party_b', 'label': 'Party B Name', 'placeholder': 'e.g., Tech Innovations LLC', 'required': True},
            {'name': 'agreement_date', 'label': 'Agreement Date', 'placeholder': 'e.g., 2025-01-15', 'required': True},
            {'name': 'purpose', 'label': 'Purpose of Disclosure', 'placeholder': 'e.g., Merger discussion, product evaluation', 'required': True, 'input_type': 'textarea'},
            {'name': 'confidential_information_definition', 'label': 'Confidential Information Definition', 'placeholder': 'Define what is considered confidential', 'required': True, 'input_type': 'textarea'},
            {'name': 'duration', 'label': 'Duration (years/months)', 'placeholder': 'e.g., 3 years', 'required': True},
            {'name': 'governing_law', 'label': 'Governing Law', 'placeholder': 'e.g., State of California', 'required': True},
            # Optional Fields
            {'name': 'exclusions', 'label': 'Exclusions', 'placeholder': 'Information excluded from confidentiality', 'required': False, 'input_type': 'textarea'},
            {'name': 'penalty_clause', 'label': 'Penalty Clause', 'placeholder': 'Penalties for breach', 'required': False},
            {'name': 'dispute_resolution', 'label': 'Dispute Resolution', 'placeholder': 'Method for resolving disputes', 'required': False, 'input_type': 'textarea'},
        ]
    },
    'partnership': {
        'name': 'Partnership Agreement',
        'fields': [
            # Required Fields
            {'name': 'partner_1_name', 'label': 'Partner 1 Name', 'placeholder': 'e.g., Alice Johnson', 'required': True},
            {'name': 'partner_2_name', 'label': 'Partner 2 Name', 'placeholder': 'e.g., Bob Smith', 'required': True},
            {'name': 'business_name', 'label': 'Business Name', 'placeholder': 'e.g., Tech Ventures LLC', 'required': True},
            {'name': 'business_purpose', 'label': 'Business Purpose', 'placeholder': 'e.g., Software development consulting', 'required': True},
            {'name': 'business_address', 'label': 'Business Address', 'placeholder': 'e.g., 501 Central Avenue, Hyderabad, Telangana, India', 'required': True, 'input_type': 'textarea'},
            {'name': 'capital_partner_1', 'label': 'Capital Contribution Partner 1 (number)', 'placeholder': 'e.g., 50000', 'required': True, 'input_type': 'number'},
            {'name': 'capital_partner_2', 'label': 'Capital Contribution Partner 2 (number)', 'placeholder': 'e.g., 50000', 'required': True, 'input_type': 'number'},
            {'name': 'profit_ratio_partner_1', 'label': 'Profit Ratio Partner 1 (%)', 'placeholder': 'e.g., 50', 'required': True, 'input_type': 'number'},
            {'name': 'profit_ratio_partner_2', 'label': 'Profit Ratio Partner 2 (%) - Must total 100%', 'placeholder': 'e.g., 50', 'required': True, 'input_type': 'number'},
            {'name': 'profit_distribution_frequency', 'label': 'Profit Distribution Frequency', 'placeholder': 'e.g., Quarterly', 'required': True},
            {'name': 'roles_partner_1', 'label': 'Roles Partner 1', 'placeholder': 'e.g., Sales and Marketing', 'required': True},
            {'name': 'roles_partner_2', 'label': 'Roles Partner 2', 'placeholder': 'e.g., Operations and Delivery', 'required': True},
            {'name': 'bank_account_signing_authority', 'label': 'Bank Account and Signing Authority', 'placeholder': 'e.g., Joint signature of both partners for payments above INR 100000', 'required': True, 'input_type': 'textarea'},
            {'name': 'start_date', 'label': 'Start Date', 'placeholder': 'e.g., 2025-04-01', 'required': True},
            {'name': 'notice_method', 'label': 'Notice Method (Communication Method)', 'placeholder': 'e.g., Registered email and courier to business address', 'required': True, 'input_type': 'textarea'},
            {'name': 'governing_law', 'label': 'Governing Law', 'placeholder': 'e.g., Laws of India', 'required': True},
            # Optional Fields
            {'name': 'loss_sharing', 'label': 'Loss Sharing Terms', 'placeholder': 'How losses are shared', 'required': False, 'input_type': 'textarea'},
            {'name': 'decision_making', 'label': 'Decision Making Rules', 'placeholder': 'e.g., Major decisions require unanimous/majority approval', 'required': False, 'input_type': 'textarea'},
            {'name': 'partner_salary_drawings', 'label': 'Partner Salary / Drawings', 'placeholder': 'e.g., Fixed monthly drawings and year-end adjustment', 'required': False, 'input_type': 'textarea'},
            {'name': 'additional_partners_details', 'label': 'Additional Partners Details', 'placeholder': 'Names and roles of partner 3 onward', 'required': False, 'input_type': 'textarea'},
            {'name': 'exit_clause', 'label': 'Exit Clause', 'placeholder': 'Conditions for partner exit', 'required': False, 'input_type': 'textarea'},
            {'name': 'new_partner_rules', 'label': 'Admission of New Partners (Detailed Rule)', 'placeholder': 'Detailed admission workflow, valuation, consent threshold, and amendment steps', 'required': False, 'input_type': 'textarea'},
            {'name': 'expulsion_clause', 'label': 'Expulsion Clause', 'placeholder': 'Grounds and procedure for expulsion of a partner', 'required': False, 'input_type': 'textarea'},
            {'name': 'non_compete_clause', 'label': 'Non-Compete Clause', 'placeholder': 'Scope, duration, and territory restrictions', 'required': False, 'input_type': 'textarea'},
            {'name': 'confidentiality_clause', 'label': 'Confidentiality Clause', 'placeholder': 'Confidentiality obligations and survival period', 'required': False, 'input_type': 'textarea'},
            {'name': 'audit_record_keeping_details', 'label': 'Audit / Record Keeping Details', 'placeholder': 'Audit frequency, inspection rights, and record retention period', 'required': False, 'input_type': 'textarea'},
            {'name': 'dissolution_terms', 'label': 'Dissolution Terms', 'placeholder': 'Terms for dissolving partnership', 'required': False, 'input_type': 'textarea'},
            {'name': 'dispute_resolution', 'label': 'Dispute Resolution', 'placeholder': 'e.g., Arbitration or mediation', 'required': False, 'input_type': 'textarea'},
        ]
    },
    'purchase': {
        'name': 'Purchase Agreement',
        'fields': [
            # Required Fields
            {'name': 'buyer_name', 'label': 'Buyer Name', 'placeholder': 'e.g., Jane Doe', 'required': True},
            {'name': 'seller_name', 'label': 'Seller Name', 'placeholder': 'e.g., John Smith', 'required': True},
            {'name': 'property_address', 'label': 'Property / Item Description', 'placeholder': 'e.g., 123 Main St, Springfield', 'required': True, 'input_type': 'textarea'},
            {'name': 'purchase_price', 'label': 'Purchase Price (number)', 'placeholder': 'e.g., 250000', 'required': True, 'input_type': 'number'},
            {'name': 'payment_terms', 'label': 'Payment Terms', 'placeholder': 'e.g., 20% deposit, balance at closing', 'required': True},
            {'name': 'bank_payment_details', 'label': 'Bank / Payment Details', 'placeholder': 'Beneficiary name, bank, account number/UPI, IFSC/SWIFT', 'required': True, 'input_type': 'textarea'},
            {'name': 'closing_date', 'label': 'Closing Date', 'placeholder': 'e.g., 2025-01-31', 'required': True},
            {'name': 'earnest_money', 'label': 'Earnest Money', 'placeholder': 'e.g., 50000', 'required': True, 'input_type': 'number'},
            {'name': 'governing_law', 'label': 'Governing Law', 'placeholder': 'e.g., State of California', 'required': True},
            {'name': 'arbitration_jurisdiction', 'label': 'Arbitration / Jurisdiction (City, State, Country)', 'placeholder': 'e.g., Hyderabad, Telangana, India', 'required': True},
            {'name': 'warranty', 'label': 'Warranty / Seller Representations', 'placeholder': 'Detailed seller warranties and representations', 'required': True, 'input_type': 'textarea'},
            {'name': 'refund_policy', 'label': 'Refund Policy / Cancellation Conditions', 'placeholder': 'Refund and cancellation conditions', 'required': True, 'input_type': 'textarea'},
            {'name': 'late_penalty', 'label': 'Late Delivery Penalty', 'placeholder': 'e.g., 1% per day', 'required': True},
            {'name': 'inspection_clause', 'label': 'Inspection Clause / Acceptance Criteria', 'placeholder': 'Detailed inspection, rejection, and acceptance workflow', 'required': True, 'input_type': 'textarea'},
            {'name': 'closing_costs_allocation', 'label': 'Closing Costs Allocation', 'placeholder': 'Allocation of taxes, registration, and legal fees', 'required': True, 'input_type': 'textarea'},
            {'name': 'failed_title_exam_consequences', 'label': 'Consequences of Failed Title Examination', 'placeholder': 'Buyer remedies and seller cure timeline', 'required': True, 'input_type': 'textarea'},
            {'name': 'financing_contingency_procedure', 'label': 'Financing Contingency Procedure', 'placeholder': 'Step-by-step procedure if financing is delayed or denied', 'required': True, 'input_type': 'textarea'},
            {'name': 'liability_terms', 'label': 'Liability / Indemnity Terms', 'placeholder': 'Caps, exclusions, and indemnity scope', 'required': True, 'input_type': 'textarea'},
            {'name': 'warranty_period', 'label': 'Warranty Period', 'placeholder': 'e.g., 12 months from closing', 'required': True},
            # Optional Fields
            {'name': 'financing_contingency', 'label': 'Financing Contingency', 'placeholder': 'Financing contingency terms', 'required': False, 'input_type': 'textarea'},
            {'name': 'title_examination_period', 'label': 'Title Examination Period', 'placeholder': 'e.g., 10 business days', 'required': False},
            {'name': 'inspection_period', 'label': 'Inspection Period', 'placeholder': 'e.g., 10 business days', 'required': False},
            {'name': 'risk_transfer', 'label': 'Risk Transfer Conditions', 'placeholder': 'When risk transfers to buyer', 'required': False},
        ]
    },
    'service': {
        'name': 'Service Agreement',
        'fields': [
            # Required Fields
            {'name': 'service_provider', 'label': 'Service Provider Name', 'placeholder': 'e.g., Creative Design Studio', 'required': True},
            {'name': 'client_name', 'label': 'Client Name', 'placeholder': 'e.g., Marketing Corp Inc', 'required': True},
            {'name': 'service_description', 'label': 'Service Description', 'placeholder': 'e.g., Logo design, branding, 3 revision rounds', 'required': True},
            {'name': 'start_date', 'label': 'Project Start Date', 'placeholder': 'e.g., 2025-02-01', 'required': True},
            {'name': 'end_date', 'label': 'End Date (must be > start date)', 'placeholder': 'e.g., 2025-02-28', 'required': True},
            {'name': 'payment_amount', 'label': 'Payment Amount (number > 0)', 'placeholder': 'e.g., 5000', 'required': True, 'input_type': 'number'},
            {'name': 'payment_schedule', 'label': 'Payment Schedule', 'placeholder': 'e.g., 50% upfront, 50% on completion', 'required': True},
            {'name': 'payment_mode', 'label': 'Payment Mode', 'placeholder': 'e.g., Bank Transfer / UPI', 'required': True},
            {'name': 'deliverables', 'label': 'Deliverables', 'placeholder': 'Specific outputs/deliverables', 'required': True, 'input_type': 'textarea'},
            {'name': 'governing_law', 'label': 'Governing Law', 'placeholder': 'e.g., State of New York', 'required': True},
            # Optional Fields
            {'name': 'project_start_date', 'label': 'Project Start Date (Alternate)', 'placeholder': 'e.g., 2025-02-01', 'required': False},
            {'name': 'acceptance_criteria', 'label': 'Acceptance Criteria', 'placeholder': 'Conditions to treat deliverables as accepted', 'required': False, 'input_type': 'textarea'},
            {'name': 'intellectual_property_owner', 'label': 'Intellectual Property Owner', 'placeholder': 'Select IP owner', 'required': False, 'input_type': 'select', 'options': ['client', 'service_provider', 'joint']},
            {'name': 'late_payment_penalty', 'label': 'Late Payment Penalty', 'placeholder': 'e.g., 1.5% per month on overdue amounts', 'required': False},
            {'name': 'support_maintenance_period', 'label': 'Support / Maintenance Period', 'placeholder': 'e.g., 90 days post-delivery support', 'required': False},
            {'name': 'force_majeure_details', 'label': 'Force Majeure Details', 'placeholder': 'e.g., natural disasters, war, government restrictions', 'required': False, 'input_type': 'textarea'},
            {'name': 'milestones', 'label': 'Milestones', 'placeholder': 'Key project milestones and deadlines', 'required': False, 'input_type': 'textarea'},
            {'name': 'penalty_clause', 'label': 'Penalty Clause', 'placeholder': 'Penalties for late delivery', 'required': False},
            {'name': 'confidentiality', 'label': 'Confidentiality Clause', 'placeholder': '', 'required': False, 'input_type': 'checkbox'},
            {'name': 'termination_clause', 'label': 'Termination Clause', 'placeholder': 'Terms for early termination', 'required': False, 'input_type': 'textarea'},
            {'name': 'dispute_resolution', 'label': 'Dispute Resolution', 'placeholder': 'e.g., Arbitration in New York', 'required': False, 'input_type': 'textarea'},
        ]
    },
}


MISSING_VALUE = ""


def get_required_fields(contract_type: str) -> list:
    """Return required field definitions for a contract type."""
    config = CONTRACT_TYPES.get(contract_type, {})
    fields = config.get('fields', [])
    # By default, every configured field is required unless explicitly marked optional.
    return [field for field in fields if field.get('required', True)]


def get_missing_required_fields(contract_type: str, fields: dict) -> list:
    """Return missing required fields as a list of dicts with name and label."""
    provided = {
        key: (str(value).strip() if value is not None else "")
        for key, value in (fields or {}).items()
    }
    missing = []
    for field in get_required_fields(contract_type):
        name = field.get('name', '')
        if not name:
            continue
        if not provided.get(name, ''):
            missing.append({
                'name': name,
                'label': field.get('label', name.replace('_', ' ').title()),
            })
    return missing


def _value_or_missing(fields: dict, key: str) -> str:
    raw = fields.get(key, "")
    text = str(raw).strip()
    return text


def _replace_unresolved_placeholders(text: str) -> str:
    """Remove unresolved placeholders and normalize whitespace."""
    cleaned = re.sub(r"\[[^\]]+\]", "", text)
    cleaned = re.sub(r"\{[A-Za-z_][A-Za-z0-9_]*\}", "", cleaned)
    cleaned = re.sub(r"[ \t]{2,}", " ", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()


def _clean_generated_contract(text: str) -> str:
    """Post-process generated drafts to remove alias-style parenthetical tags and filler text."""
    cleaned = text
    # Remove alias-style terms such as ("Agreement"), ("Company"), ("Employee").
    cleaned = re.sub(r"\(\"[A-Za-z][A-Za-z\s-]*\"\)", "", cleaned)
    cleaned = re.sub(r"\(collectively,\s*the\s*\"[A-Za-z][A-Za-z\s-]*\"\)", "", cleaned, flags=re.IGNORECASE)
    cleaned = cleaned.replace("Not specified by parties", "")
    cleaned = re.sub(r"[ \t]{2,}", " ", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()


def _first_value(fields: dict, keys: list[str]) -> str:
    """Return first non-empty value from the provided key list."""
    for key in keys:
        val = str(fields.get(key, "") or "").strip()
        if val:
            return val
    return ""


def _format_inr_amount(value: str) -> str:
    """Format numeric string as Indian Rupee amount where possible."""
    text = str(value or "").strip().replace(",", "")
    if not text:
        return ""
    try:
        amount = float(text)
        if amount.is_integer():
            return f"₹{int(amount):,}"
        return f"₹{amount:,.2f}"
    except Exception:
        return value


def _format_governing_law_text(value: str) -> str:
    """Normalize governing law text to a clean State, Country format when possible."""
    text = str(value or "").strip()
    if not text:
        return text
    compact = re.sub(r"\s+", " ", text)
    if ',' in compact:
        return ", ".join([p.strip() for p in compact.split(',') if p.strip()])
    return f"{compact}, India"


def _derive_contextual_provisions(contract_type: str, fields: dict) -> list[str]:
    """Create additional useful legal provisions inferred from user input values."""
    provisions = []

    governing_law = _first_value(fields, ['governing_law', 'jurisdiction'])
    dispute_method = _first_value(fields, ['dispute_resolution_method', 'dispute_resolution'])
    liability_terms = _first_value(fields, ['liability_terms'])

    if contract_type == 'employment':
        salary = _first_value(fields, ['salary'])
        salary_frequency = _first_value(fields, ['salary_frequency'])
        notice_period = _first_value(fields, ['notice_period', 'notice_period_days'])
        working_hours = _first_value(fields, ['working_hours', 'work_hours'])
        work_location = _first_value(fields, ['work_location', 'employment_place'])

        if salary:
            frequency_text = f" on a {salary_frequency} basis" if salary_frequency else ""
            provisions.append(
                f"Compensation Administration: Salary of {salary}{frequency_text} will be paid subject to applicable statutory deductions, payroll compliance, and tax withholdings."
            )
        if working_hours or work_location:
            details = ", ".join([x for x in [f"working hours {working_hours}" if working_hours else "", f"work location {work_location}" if work_location else ""] if x])
            provisions.append(
                f"Attendance and Work Performance: The Employee shall comply with agreed {details} and maintain timely reporting and handover standards."
            )
        if notice_period:
            provisions.append(
                f"Exit and Handover: During a notice period of {notice_period}, the Employee shall provide a complete transition of files, credentials, and pending assignments."
            )

    elif contract_type == 'nda':
        duration = _first_value(fields, ['duration', 'agreement_duration'])
        confidential_scope = _first_value(fields, ['confidential_information_definition', 'confidential_info'])
        if duration:
            provisions.append(
                f"Survival of Confidentiality: Confidentiality obligations will survive termination and continue for at least {duration}, except for trade secrets which remain protected for as long as legally permissible."
            )
        if confidential_scope:
            provisions.append(
                f"Information Security Controls: Confidential information including {confidential_scope} shall be handled using need-to-know access controls and reasonable security safeguards."
            )

    elif contract_type == 'service':
        service_desc = _first_value(fields, ['service_description'])
        timeline = _first_value(fields, ['end_date'])
        payment_schedule = _first_value(fields, ['payment_schedule'])
        if service_desc:
            provisions.append(
                f"Deliverable Acceptance: Services described as {service_desc} shall be deemed accepted upon written confirmation or deemed acceptance if no material objections are raised within a reasonable review period."
            )
        if timeline:
            provisions.append(
                f"Project Timeline Discipline: Parties will cooperate in good faith to meet the target completion date of {timeline}, including timely approvals and dependency clearances."
            )
        if payment_schedule:
            provisions.append(
                f"Invoice and Payment Governance: Payment shall follow the schedule ({payment_schedule}) and undisputed invoices should be settled within mutually agreed timelines."
            )

    elif contract_type == 'lease':
        rent = _first_value(fields, ['rent_amount', 'monthly_rent'])
        due_day = _first_value(fields, ['payment_due_date'])
        deposit = _first_value(fields, ['security_deposit'])
        if rent:
            due_text = f" on or before day {due_day} of each month" if due_day else ""
            provisions.append(
                f"Rent Payment Discipline: Monthly rent of {rent} shall be paid{due_text}, and chronic delay may constitute a material breach."
            )
        if deposit:
            provisions.append(
                f"Security Deposit Handling: Deposit amount of {deposit} shall be held and adjusted only for documented dues, damages beyond normal wear and tear, or unpaid utilities/rent."
            )

    elif contract_type == 'partnership':
        capital_1 = _first_value(fields, ['capital_partner_1', 'capital_contribution1'])
        capital_2 = _first_value(fields, ['capital_partner_2', 'capital_contribution2'])
        profit_1 = _first_value(fields, ['profit_ratio_partner_1', 'profit_sharing1'])
        profit_2 = _first_value(fields, ['profit_ratio_partner_2', 'profit_sharing2'])
        if capital_1 or capital_2:
            provisions.append(
                f"Capital Accountability: Partner capital contributions ({capital_1 or 'as agreed'}, {capital_2 or 'as agreed'}) will be recorded in books with transparent partner access."
            )
        if profit_1 or profit_2:
            provisions.append(
                f"Profit Allocation Controls: Profit sharing ratio ({profit_1 or 'as agreed'} / {profit_2 or 'as agreed'}) shall be applied after statutory dues, approved expenses, and reserves."
            )

    elif contract_type == 'purchase':
        price = _first_value(fields, ['price', 'purchase_price'])
        delivery = _first_value(fields, ['delivery_date'])
        payment_terms = _first_value(fields, ['payment_terms', 'payment_method'])
        if price:
            provisions.append(
                f"Commercial Settlement: Purchase value of {price} is subject to successful completion of delivery obligations, document transfer, and tax invoice issuance."
            )
        if delivery:
            provisions.append(
                f"Inspection and Acceptance: Buyer may inspect goods/services at delivery ({delivery}) and notify material non-conformity within a reasonable period."
            )
        if payment_terms:
            provisions.append(
                f"Payment Execution: Payment shall be processed using agreed terms/method ({payment_terms}) with proof of payment retained by both parties."
            )

    if dispute_method:
        provisions.append(f"Dispute Escalation Protocol: Disputes shall first be attempted through good-faith negotiation and then handled as per agreed mechanism ({dispute_method}).")
    if governing_law:
        provisions.append(f"Applicable Law Clarification: This contract is intended to be interpreted and enforced in accordance with {governing_law}.")
    if liability_terms:
        provisions.append(f"Risk Allocation Clarification: Liability position stated by parties shall be applied as follows: {liability_terms}.")

    return provisions


def _insert_points_under_section(contract_text: str, section_heading: str, points: list[str]) -> str:
    """Insert contextual points directly under a numbered section heading."""
    if not points:
        return contract_text

    unique_points = []
    for point in points:
        text = str(point or "").strip()
        if not text:
            continue
        if text in contract_text:
            continue
        if text in unique_points:
            continue
        unique_points.append(text)

    if not unique_points:
        return contract_text

    pattern = re.compile(rf"(?m)^{re.escape(section_heading)}\s*$")
    match = pattern.search(contract_text)
    if not match:
        return contract_text

    insertion = "\n" + "\n".join(unique_points)
    return contract_text[:match.end()] + insertion + contract_text[match.end():]


def _merge_contextual_provisions(contract_type: str, contract_text: str, provisions: list[str]) -> str:
    """Merge contextual provisions into existing eligible sections without creating a separate section."""
    if not provisions:
        return contract_text

    if contract_type == 'partnership':
        return contract_text

    heading_map = {
        'employment': {
            'Compensation Administration': '2. COMPENSATION AND BENEFITS',
            'Attendance and Work Performance': '1. POSITION AND EMPLOYMENT TERMS',
            'Exit and Handover': '5. TERM AND TERMINATION',
            'Dispute Escalation Protocol': '7. GOVERNING LAW AND JURISDICTION',
            'Applicable Law Clarification': '7. GOVERNING LAW AND JURISDICTION',
            'Risk Allocation Clarification': '6. COMPLIANCE AND CONDUCT',
        },
        'service': {
            'Deliverable Acceptance': '1. SCOPE OF SERVICES',
            'Project Timeline Discipline': '2. TERM AND TIMELINE',
            'Invoice and Payment Governance': '3. COMPENSATION AND PAYMENT TERMS',
            'Dispute Escalation Protocol': '11. DISPUTE RESOLUTION',
            'Applicable Law Clarification': '11. DISPUTE RESOLUTION',
            'Risk Allocation Clarification': '7. LIMITATION OF LIABILITY',
        },
        'lease': {
            'Rent Payment Discipline': '3. RENT AND PAYMENT TERMS',
            'Security Deposit Handling': '13. SECURITY DEPOSIT RETURN',
            'Dispute Escalation Protocol': '14. DISPUTE RESOLUTION',
            'Applicable Law Clarification': '15. GOVERNING LAW',
            'Risk Allocation Clarification': '11. DEFAULT AND REMEDIES',
        },
        'partnership': {
            'Capital Accountability': '3. CAPITAL CONTRIBUTIONS',
            'Profit Allocation Controls': '4. OWNERSHIP AND PROFIT/LOSS SHARING',
            'Dispute Escalation Protocol': '11. DISPUTE RESOLUTION',
            'Applicable Law Clarification': '13. GOVERNING LAW',
            'Risk Allocation Clarification': '10. DUTY OF CARE AND GOOD FAITH',
        },
        'purchase': {
            'Commercial Settlement': '2. PURCHASE PRICE AND PAYMENT',
            'Inspection and Acceptance': '5. INSPECTION AND APPRAISAL CONTINGENCY',
            'Payment Execution': '2. PURCHASE PRICE AND PAYMENT',
            'Dispute Escalation Protocol': '14. DISPUTE RESOLUTION, LIABILITY, AND INDEMNITY',
            'Applicable Law Clarification': '16. GOVERNING LAW',
            'Risk Allocation Clarification': '14. DISPUTE RESOLUTION, LIABILITY, AND INDEMNITY',
        },
    }

    contract_mapping = heading_map.get(contract_type, {})
    if not contract_mapping:
        return contract_text

    grouped: dict[str, list[str]] = {}
    for provision in provisions:
        label, _, detail = provision.partition(':')
        label = label.strip()
        detail = detail.strip() if detail else provision.strip()
        section_heading = contract_mapping.get(label)
        if not section_heading:
            continue
        grouped.setdefault(section_heading, []).append(detail)

    merged_text = contract_text
    for section_heading, points in grouped.items():
        merged_text = _insert_points_under_section(merged_text, section_heading, points)

    return merged_text


def _insert_before_execution_block(contract_text: str, section_text: str) -> str:
    """Insert additional section before signatures/execution block if present."""
    if not section_text:
        return contract_text

    if "ADDITIONAL CONTEXTUAL PROVISIONS" in contract_text:
        return contract_text

    marker = re.search(r"(?im)^\s*(?:\d+\.\s+SIGNATURES|SIGNATURES|IN WITNESS WHEREOF)\b", contract_text)
    if marker:
        start = marker.start()
        before = contract_text[:start].rstrip()
        after = contract_text[start:].lstrip()
        return f"{before}\n\n{section_text}\n\n{after}".strip()

    return f"{contract_text.rstrip()}\n\n{section_text}".strip()


def _nda_template(fields: dict) -> str:
    """Professional NDA template with concise structure and fixed section numbering (1-10)."""
    disclosing = _first_value(fields, ['party_a', 'disclosing_party'])
    receiving = _first_value(fields, ['party_b', 'receiving_party'])
    effective = _first_value(fields, ['agreement_date', 'effective_date'])
    term = _first_value(fields, ['duration', 'agreement_duration'])
    context = _first_value(fields, ['purpose'])
    exclusions = _first_value(fields, ['exclusions'])
    confidential_scope = _first_value(fields, ['confidential_information_definition', 'confidential_info'])
    dispute_method = _first_value(fields, ['dispute_resolution_method', 'dispute_resolution'])
    governing_law = _first_value(fields, ['governing_law', 'jurisdiction'])
    liability_terms = _first_value(fields, ['liability_terms'])

    if not disclosing:
        disclosing = "Disclosing Party"
    if not receiving:
        receiving = "Receiving Party"
    if not effective:
        effective = "the Effective Date"
    if not term:
        term = "2 years"
    if not context:
        context = "potential business discussions and evaluation activities"
    if not governing_law:
        governing_law = "the applicable laws of the governing jurisdiction"

    lines = [
        "NON-DISCLOSURE AGREEMENT",
        "",
        f"This Non-Disclosure Agreement (\"Agreement\") is entered into as of {effective}, between {disclosing} (\"Disclosing Party\") and {receiving} (\"Receiving Party\").",
        "",
        "WHEREAS, the Disclosing Party possesses confidential and proprietary information;",
        "",
        f"WHEREAS, the parties intend to exchange information in connection with {context};",
        "",
        "NOW, THEREFORE, the parties agree as follows:",
        "",
        "1. CONFIDENTIAL INFORMATION",
        "Confidential Information means non-public business, technical, commercial, legal, or financial information disclosed in any form.",
    ]

    if confidential_scope:
        lines.extend([
            "",
            f"For clarity, Confidential Information includes: {confidential_scope}.",
        ])

    lines.extend([
        "",
        "2. EXCLUSIONS",
        "Confidential Information does not include information that is publicly available without breach, already known lawfully, independently developed without use of disclosed information, or lawfully received from a third party without confidentiality restrictions.",
    ])

    if exclusions:
        lines.extend([
            "",
            f"Additional agreed exclusions: {exclusions}.",
        ])

    lines.extend([
        "",
        "3. PERMITTED PURPOSE AND USE",
        f"The Receiving Party shall use Confidential Information solely for {context} and for no other purpose without prior written consent of the Disclosing Party.",
        "",
        "4. NON-DISCLOSURE OBLIGATIONS",
        "The Receiving Party shall protect Confidential Information with reasonable administrative, technical, and physical safeguards, restrict access to need-to-know personnel, and not disclose it to any third party without written authorization. All permitted recipients must be bound by equivalent confidentiality obligations.",
    ])

    lines.extend([
        "",
        "5. REQUIRED DISCLOSURE",
        "If disclosure is required by law, court order, or regulator, the Receiving Party shall provide prompt notice (where legally permitted), cooperate in protective measures, and disclose only the minimum legally required information. Any unauthorized access, loss, or breach affecting Confidential Information shall be notified to the Disclosing Party without undue delay.",
        "",
        "6. TERM, RETURN, AND SURVIVAL",
        f"This Agreement is effective from {effective} and remains in force for {term}. Upon request or termination, the Receiving Party shall promptly return or securely destroy Confidential Information, and confidentiality duties survive for the stated term (and for trade secrets as long as legally protected).",
        "",
        "7. REMEDIES AND LIABILITY",
        "Unauthorized use or disclosure may cause irreparable harm, and the Disclosing Party may seek injunctive or equitable relief in addition to other legal remedies.",
    ])

    if liability_terms:
        lines.extend([
            "",
            f"Liability allocation agreed by the parties: {liability_terms}.",
        ])

    if not dispute_method:
        dispute_method = "good-faith negotiation, followed by arbitration if unresolved"

    lines.extend([
        "",
        "8. DISPUTE RESOLUTION",
        f"Any dispute arising out of this Agreement shall be resolved through {dispute_method}.",
        "",
        "9. GOVERNING LAW",
        f"This Agreement shall be governed by and construed under the laws of {governing_law}.",
        "",
        "10. ENTIRE AGREEMENT AND SIGNATURES",
        "This Agreement is the complete understanding between the parties concerning confidentiality and may be amended only in writing signed by both parties. If any provision is unenforceable, the remaining provisions remain effective. Electronic signatures and counterparts are valid and enforceable.",
        "",
        "IN WITNESS WHEREOF, the parties have executed this Agreement.",
        "",
        "DISCLOSING PARTY:",
        f"{disclosing}",
        "",
        "By: ___________________________",
        "Authorized Signature",
        "",
        "Name: _________________________",
        "Title: __________________________",
        "Date: ___________________________",
        "",
        "RECEIVING PARTY:",
        f"{receiving}",
        "",
        "By: ___________________________",
        "Authorized Signature",
        "",
        "Name: _________________________",
        "Title: __________________________",
        "Date: ___________________________",
    ])

    return "\n".join(lines).strip()


def _employment_template(fields: dict) -> str:
    """Professional Employment Agreement template with legal formatting and proper structure."""
    employer = _value_or_missing(fields, 'employer_name')
    employee = _value_or_missing(fields, 'employee_name')
    position = _value_or_missing(fields, 'job_title')
    start_date = _value_or_missing(fields, 'start_date')
    salary = _value_or_missing(fields, 'salary')
    salary_frequency = _value_or_missing(fields, 'salary_frequency')
    employment_type = _value_or_missing(fields, 'employment_type')
    work_location = _value_or_missing(fields, 'work_location')
    working_hours = _value_or_missing(fields, 'working_hours')
    notice_period = _value_or_missing(fields, 'notice_period')
    governing_law = _value_or_missing(fields, 'governing_law')
    benefits = _value_or_missing(fields, 'benefits')
    probation_period = _value_or_missing(fields, 'probation_period')

    def to_bullets(text: str) -> str:
        if not text:
            return ""
        items = [item.strip(" -\t") for item in re.split(r"[\n;,]+", text) if item.strip()]
        if not items:
            return ""
        return "\n".join([f"- {item}" for item in items])

    lines = [
        "EMPLOYMENT AGREEMENT",
        "",
        f"This Employment Agreement (\"Agreement\") is entered into as of the date of execution, between {employer} (\"Employer\") and {employee} (\"Employee\").",
        "",
        "WHEREAS, the Employer desires to employ the Employee, and the Employee desires to accept such employment, upon the terms and conditions set forth herein.",
        "",
        "NOW, THEREFORE, in consideration of the mutual covenants and agreements contained herein, the parties agree as follows:",
        "",
        "1. POSITION AND EMPLOYMENT TERMS",
        f"The Employer hereby appoints the Employee to serve as {position}, effective {start_date}. The Employee shall serve on a {employment_type} basis at {work_location}, with working hours of {working_hours}.",
    ]
    
    if probation_period:
        lines.append(f"The Employee shall be subject to an initial probation period of {probation_period}, during which either party may terminate employment without notice.")
    
    lines.extend([
        "",
        "2. COMPENSATION AND BENEFITS",
        f"The Employer shall provide the Employee with a compensation package as follows:",
        "",
        f"a) **Base Salary:** {salary} per {salary_frequency}",
    ])
    
    if benefits:
        lines.append(f"b) **Benefits:** The Employee shall be entitled to the following benefits:")
        lines.append("")
        benefits_list = to_bullets(benefits)
        if benefits_list:
            lines.append(benefits_list)
    
    lines.extend([
        "",
        "3. DUTIES AND RESPONSIBILITIES",
        "The Employee shall faithfully and diligently perform all lawful duties assigned by the Employer. The Employee is expected to maintain professional conduct, comply with company policies, and act in the best interests of the Employer. The Employee's specific responsibilities and any performance metrics shall be communicated by the Employer.",
        "",
        "4. CONFIDENTIALITY AND INTELLECTUAL PROPERTY",
        "All confidential information, trade secrets, business plans, customer lists, and strategic information accessed or developed during the course of employment remain the exclusive property of the Employer. The Employee shall not disclose such information except for legitimate business purposes. All work product, inventions, and materials created in the course of employment shall vest in and remain the property of the Employer.",
        "",
        "5. TERM AND TERMINATION",
    ])
    
    if notice_period:
        lines.append(f"Either party may terminate this Agreement by providing {notice_period} prior written notice to the other party. Upon termination, the Employee shall complete an orderly transition, return all company property, and transfer all pending work.")
    
    lines.extend([
        "",
        "6. COMPLIANCE AND CONDUCT",
        "The Employee shall comply with all applicable laws, regulations, and company policies. The Employee shall maintain professional standards of conduct and shall not engage in any unlawful or unethical behavior.",
        "",
        "7. GOVERNING LAW AND JURISDICTION",
        f"This Agreement shall be governed by and construed in accordance with the laws of {governing_law}. Any disputes arising under this Agreement shall be resolved in the courts of that jurisdiction.",
        "",
        "8. AT-WILL EMPLOYMENT",
        "Except as otherwise provided in this Agreement, employment under this Agreement is at-will, meaning either party may terminate the employment relationship at any time, for any reason, with or without cause.",
        "",
        "9. ENTIRE AGREEMENT",
        "This Agreement constitutes the entire agreement between the parties with respect to employment and supersedes all prior negotiations, representations, and agreements, whether written or oral.",
        "",
        "10. AMENDMENTS",
        "No amendment or modification of this Agreement shall be valid unless made in writing and signed by both the Employer and the Employee.",
        "",
        "IN WITNESS WHEREOF, the parties have executed this Agreement as of the date first written above.",
        "",
        "EMPLOYER:",
        f"{employer}",
        "",
        "By: ___________________________",
        "Authorized Signature",
        "",
        "Name: _________________________",
        "Title: __________________________",
        "Date: ___________________________",
        "",
        "EMPLOYEE:",
        f"{employee}",
        "",
        "Signature: _________________________",
        "Name: _________________________",
        "Date: ___________________________",
    ])

    return "\n".join(lines).strip()


def _service_template(fields: dict) -> str:
    """Professional Service Agreement template with legal formatting."""
    provider = _value_or_missing(fields, 'service_provider')
    client = _value_or_missing(fields, 'client_name')
    scope = _value_or_missing(fields, 'service_description')
    fee = _value_or_missing(fields, 'payment_amount')
    start_date = _first_value(fields, ['project_start_date', 'start_date'])
    end_date = _value_or_missing(fields, 'end_date')
    payment = _value_or_missing(fields, 'payment_schedule')
    payment_mode = _value_or_missing(fields, 'payment_mode')
    governing_law = _value_or_missing(fields, 'governing_law')
    dispute_method = _value_or_missing(fields, 'dispute_resolution')
    deliverables = _value_or_missing(fields, 'deliverables')
    ip_owner = _value_or_missing(fields, 'intellectual_property_owner')
    late_payment_penalty = _value_or_missing(fields, 'late_payment_penalty')
    acceptance_criteria = _value_or_missing(fields, 'acceptance_criteria')
    support_period = _value_or_missing(fields, 'support_maintenance_period')
    force_majeure_details = _value_or_missing(fields, 'force_majeure_details')
    
    def to_bullets(text: str) -> str:
        if not text:
            return ""
        items = [item.strip(" -\t") for item in re.split(r"[\n;,]+", text) if item.strip()]
        if not items:
            return ""
        return "\n".join([f"- {item}" for item in items])

    lines = [
        "SERVICE AGREEMENT",
        "",
        f"This Service Agreement (\"Agreement\") is entered into as of the date of execution, between {provider} (\"Service Provider\"), and {client} (\"Client\").",
        "",
        "WHEREAS, the Client desires to retain the Service Provider to provide certain professional services, and the Service Provider agrees to provide such services on the terms and conditions set forth herein.",
        "",
        "NOW, THEREFORE, the parties agree as follows:",
        "",
        "1. SCOPE OF SERVICES",
        f"The Service Provider agrees to provide the following services (\"Services\"): {scope}",
    ]
    
    if deliverables:
        deliverables_list = to_bullets(deliverables)
        if deliverables_list:
            lines.extend([
                "",
                "The Services shall result in the following deliverables:",
                deliverables_list,
            ])

    if acceptance_criteria:
        lines.extend([
            "",
            f"Acceptance Criteria: The Services and deliverables shall be treated as accepted only when the following criteria are met: {acceptance_criteria}",
        ])
    
    lines.extend([
        "",
        "2. TERM AND TIMELINE",
        f"The Services shall commence on **Project Start Date:** {start_date} and shall be completed by {end_date}, unless extended by mutual written agreement. Time is of the essence in this Agreement.",
        "",
        "3. COMPENSATION AND PAYMENT TERMS",
        f"a) **Total Fee:** The Client shall pay the Service Provider a total fee of {fee} for the full scope of Services.",
        "",
        f"b) **Payment Terms:** {payment}",
        "",
        f"c) **Payment Mode:** Payments shall be made via {payment_mode}.",
        "",
        "d) **Invoicing:** The Service Provider shall invoice the Client upon completion of Services or at mutually agreed intervals, with payment due within thirty (30) days of receipt of invoice.",
        "",
        f"e) **Late Payment:** Any overdue amount shall attract late payment charges of {late_payment_penalty or '1.5% per month on outstanding dues'} until fully paid.",
        "",
        "4. REPRESENTATIONS AND WARRANTIES",
        "The Service Provider represents and warrants that:",
        "- Services will be performed in a professional, competent, and timely manner;",
        "- Services will comply with all applicable laws and regulations;",
        "- Service Provider has the authority and capability to perform the Services;",
        "- Deliverables shall not infringe upon any third-party intellectual property rights.",
        "",
        "5. INTELLECTUAL PROPERTY OWNERSHIP",
        "a) All work product, deliverables, documents, and materials created under this Agreement shall be owned as specified below.",
        "",
        "b) The Service Provider retains rights to use general methodologies, process improvements, and pre-existing materials provided they are not incorporated into the final deliverables.",
        "",
        "6. CONFIDENTIALITY",
        "Each party shall maintain in confidence all proprietary, sensitive, or non-public information disclosed by the other party and shall use such information solely to perform obligations under this Agreement.",
        "",
        "7. LIMITATION OF LIABILITY",
        "In no event shall either party be liable to the other for indirect, incidental, consequential, or punitive damages arising under this Agreement.",
        "",
        "8. TERMINATION",
        "a) Either party may terminate this Agreement with thirty (30) days' written notice to the other party.",
        "",
        "b) Upon termination, the Client shall pay the Service Provider for all Services rendered through the termination date, calculated on a pro-rata basis.",
        "",
        f"c) Force Majeure: A party shall not be liable for delay or failure caused by events beyond reasonable control ({force_majeure_details or 'including natural disasters, war, labor disturbances, and governmental restrictions'}), provided prompt written notice is given and performance resumes as soon as practicable.",
        "",
        "9. INDEPENDENT CONTRACTOR",
        "The Service Provider is an independent contractor and not an employee, agent, or partner of the Client. The Service Provider is responsible for all payroll taxes, business insurance, and related expenses.",
        "",
        "10. EXPENSES",
        "The Client shall reimburse the Service Provider for reasonable, pre-approved out-of-pocket expenses directly related to the Services.",
        "",
        "11. DISPUTE RESOLUTION",
        f"Any disputes arising from this Agreement shall be resolved through {dispute_method or 'good-faith negotiation followed by arbitration'} and governed by the laws of {governing_law}.",
        "",
        "12. ENTIRE AGREEMENT",
        "This Agreement constitutes the entire understanding between the parties and supersedes all prior negotiations, representations, and agreements.",
        "",
        "IN WITNESS WHEREOF, the parties have executed this Agreement.",
        "",
        "SERVICE PROVIDER:",
        f"{provider}",
        "",
        "By: ___________________________",
        "Authorized Signature",
        "",
        "Name: _________________________",
        "Date: ___________________________",
        "",
        "CLIENT:",
        f"{client}",
        "",
        "By: ___________________________",
        "Authorized Signature",
        "",
        "Name: _________________________",
        "Title: __________________________",
        "Date: ___________________________",
    ])

    owner_text = {
        'client': 'The Client shall exclusively own all final work product, deliverables, and associated intellectual property rights upon full payment.',
        'service_provider': 'The Service Provider shall retain ownership of all work product and grant the Client a limited, non-exclusive license for internal use.',
        'joint': 'The parties shall jointly own the final work product and may use it in accordance with mutually agreed written usage terms.',
    }.get((ip_owner or '').lower(), 'The Client shall exclusively own all final work product, deliverables, and associated intellectual property rights upon full payment.')

    support_text = support_period or 'No separate maintenance period is committed unless otherwise agreed in writing.'

    lines.insert(lines.index("6. CONFIDENTIALITY") - 1, owner_text)
    lines.insert(lines.index("11. DISPUTE RESOLUTION") - 1, f"Support and Maintenance: {support_text}")
    lines.insert(lines.index("11. DISPUTE RESOLUTION") - 1, "")

    return "\n".join(lines).strip()


def _partnership_template(fields: dict) -> str:
    """Professional Partnership Agreement template with proper structure and legal formatting."""
    partner1 = _value_or_missing(fields, 'partner_1_name')
    partner2 = _value_or_missing(fields, 'partner_2_name')
    business = _value_or_missing(fields, 'business_name')
    purpose = _value_or_missing(fields, 'business_purpose')
    business_address = _value_or_missing(fields, 'business_address')
    capital_p1 = _value_or_missing(fields, 'capital_partner_1')
    capital_p2 = _value_or_missing(fields, 'capital_partner_2')
    profit_p1 = _value_or_missing(fields, 'profit_ratio_partner_1')
    profit_p2 = _value_or_missing(fields, 'profit_ratio_partner_2')
    profit_frequency = _value_or_missing(fields, 'profit_distribution_frequency')
    roles_p1 = _value_or_missing(fields, 'roles_partner_1')
    roles_p2 = _value_or_missing(fields, 'roles_partner_2')
    bank_authority = _value_or_missing(fields, 'bank_account_signing_authority')
    start_date = _value_or_missing(fields, 'start_date')
    notice_method = _value_or_missing(fields, 'notice_method')
    governing_law = _value_or_missing(fields, 'governing_law')
    decision_making = _value_or_missing(fields, 'decision_making')
    loss_sharing = _value_or_missing(fields, 'loss_sharing')
    partner_salary_drawings = _value_or_missing(fields, 'partner_salary_drawings')
    additional_partners_details = _value_or_missing(fields, 'additional_partners_details')
    new_partner_rules = _value_or_missing(fields, 'new_partner_rules')
    expulsion_clause = _value_or_missing(fields, 'expulsion_clause')
    non_compete_clause = _value_or_missing(fields, 'non_compete_clause')
    confidentiality_clause = _value_or_missing(fields, 'confidentiality_clause')
    audit_details = _value_or_missing(fields, 'audit_record_keeping_details')
    exit_clause = _value_or_missing(fields, 'exit_clause')
    dissolution_terms = _value_or_missing(fields, 'dissolution_terms')
    dispute_resolution = _value_or_missing(fields, 'dispute_resolution')
    
    lines = [
        "PARTNERSHIP AGREEMENT",
        "",
        f"This Partnership Agreement (\"Agreement\") is effective as of {start_date} (\"Effective Date\"), and is entered into between {partner1} and {partner2} (collectively, the \"Partners\").",
        "",
        f"WHEREAS, the Partners intend to associate together as partners for the purpose of conducting a business known as {business};",
        "",
        "WHEREAS, the Partners desire to define their rights, obligations, and responsibilities with respect to the Partnership;",
        "",
        "NOW, THEREFORE, in consideration of the mutual covenants and agreements herein, the parties agree as follows:",
        "",
        "1. PARTNERSHIP FORMATION",
        f"The Partners hereby form a general partnership under the name {business} (\"Partnership\") for the purpose of: {purpose}",
        "",
        "2. PRINCIPAL PLACE OF BUSINESS",
        f"The principal place of business of the Partnership shall be {business_address}. Any change in this address shall require prior written consent of both Partners.",
        "",
        "3. CAPITAL CONTRIBUTIONS",
        "The capital contributions of each Partner to the Partnership are as follows:",
        "",
        f"a) **{partner1}:** {capital_p1}",
        "",
        f"b) **{partner2}:** {capital_p2}",
        "",
        "Capital contributions shall be made within thirty (30) days of the Effective Date. Each Partner's capital account shall be maintained and tracked for accounting purposes.",
        "",
        "4. OWNERSHIP AND PROFIT/LOSS SHARING",
        "Ownership and profit/loss sharing in the Partnership shall be allocated as follows:",
        "",
        f"a) **{partner1}:** {profit_p1}%",
        "",
        f"b) **{partner2}:** {profit_p2}%",
        "",
        f"Profit distributions shall be made on a {profit_frequency} basis after payment of taxes, statutory dues, approved reserves, and liabilities.",
        "",
        f"Loss sharing arrangement: {loss_sharing if loss_sharing else 'Losses shall be borne by the Partners in proportion to their profit-sharing percentages unless otherwise agreed in writing.'}",
        "",
        "5. ROLES AND RESPONSIBILITIES",
        f"The Partners shall assume the following roles and responsibilities:",
        "",
        f"a) **{partner1}:** {roles_p1}",
        "",
        f"b) **{partner2}:** {roles_p2}",
        "",
        "Each Partner shall devote their attention to the Partnership and perform their assigned duties professionally and diligently.",
        "",
        f"Additional partner allocation details: {additional_partners_details if additional_partners_details else 'No additional partners are designated at execution.'}",
        "",
        "6. MANAGEMENT, BANKING, AND DECISION MAKING",
        f"Bank account operation and signing authority shall be governed as follows: {bank_authority}",
        "",
    ]
    
    if decision_making:
        lines.append(f"Management and decision-making authority shall be governed as follows: {decision_making}")
    else:
        lines.extend([
            "Routine operational decisions may be made by either Partner in line with assigned roles.",
            "Major decisions, including debt creation, admission of a new partner, amendment of this Agreement, and dissolution, shall require unanimous written consent.",
            "Each Partner shall have voting rights as mutually agreed under this Agreement.",
        ])
    
    lines.extend([
        "",
        "7. BOOKS, RECORDS, AND ACCOUNTING",
        "The Partnership shall maintain complete and accurate books of account reflecting all transactions.",
        "The fiscal year shall be the calendar year unless changed by mutual written consent.",
        "Each Partner shall have inspection rights over records and supporting vouchers during business hours upon reasonable notice.",
        f"Audit and record-keeping details: {audit_details if audit_details else 'Formal financial statements shall be prepared at year-end, and records shall be retained for at least eight (8) years.'}",
        "",
        "8. PARTNER SALARY AND DRAWINGS",
        f"Partner salary and drawings shall be governed as follows: {partner_salary_drawings if partner_salary_drawings else 'No Partner shall draw salary except as mutually approved in writing. Drawings, if any, shall be adjusted against final profit entitlement.'}",
        "",
        "9. ADMISSION OF NEW PARTNERS",
        f"New partner admission shall be governed as follows: {new_partner_rules if new_partner_rules else 'A new partner may be admitted only with unanimous written consent, completion of due diligence, valuation of existing partnership interest, execution of a deed of admission, and capital contribution on agreed terms.'}",
        "",
        "10. WITHDRAWAL, EXIT, AND EXPULSION",
        f"Exit and withdrawal terms: {exit_clause if exit_clause else 'A Partner intending to exit shall provide at least ninety (90) days written notice, and valuation of outgoing interest shall be completed by an independent valuer jointly appointed by the Partners.'}",
        "",
        f"Expulsion clause: {expulsion_clause if expulsion_clause else 'A Partner may be expelled only for material breach, fraud, gross misconduct, or willful neglect after written notice and a reasonable opportunity to respond.'}",
        "",
        "11. CONFIDENTIALITY AND NON-COMPETE",
        f"Confidentiality obligations: {confidentiality_clause if confidentiality_clause else 'Each Partner shall keep all proprietary, client, financial, and operational information strictly confidential during and after the term of this Agreement.'}",
        "",
        f"Non-compete restrictions: {non_compete_clause if non_compete_clause else 'During the term of this Agreement and for twelve (12) months after exit, a Partner shall not engage in a competing business within the agreed business territory without prior written consent.'}",
        "",
        "12. DISPUTE RESOLUTION",
    ])
    
    if dispute_resolution:
        lines.append(f"Disputes among Partners shall be resolved as follows: {dispute_resolution}")
    else:
        lines.append("Disputes shall be resolved through mediation or arbitration before resorting to litigation.")
    
    lines.extend([
        "",
        "13. DISSOLUTION AND WIND-UP",
        f"Dissolution terms: {dissolution_terms if dissolution_terms else 'The Partnership may be dissolved by unanimous written consent, insolvency, or operation of law. Upon dissolution, assets shall be applied first to liabilities and then distributed to Partners based on final capital and profit-sharing accounts.'}",
        "",
        "14. NOTICES",
        f"All notices and formal communications under this Agreement shall be valid only if delivered through the following method: {notice_method}.",
        "",
        "15. GOVERNING LAW",
        f"This Agreement shall be governed by and construed in accordance with the laws of {governing_law}.",
        "",
        "16. AMENDMENT",
        "No amendment or modification of this Agreement shall be valid unless made in writing and signed by all Partners.",
        "",
        "17. ENTIRE AGREEMENT",
        "This Agreement constitutes the entire agreement between the Partners and supersedes all prior negotiations and understandings.",
        "",
        "IN WITNESS WHEREOF, the Partners have executed this Agreement.",
        "",
        f"PARTNER 1:",
        f"{partner1}",
        "",
        "Signature: ___________________________",
        "Print Name: _________________________",
        "Date: ___________________________",
        "",
        f"PARTNER 2:",
        f"{partner2}",
        "",
        "Signature: ___________________________",
        "Print Name: _________________________",
        "Date: ___________________________",
    ])

    return "\n".join(lines).strip()


def _lease_template(fields: dict) -> str:
    """Professional Commercial Lease Agreement template with legal formatting."""
    landlord = _value_or_missing(fields, 'landlord_name')
    tenant = _value_or_missing(fields, 'tenant_name')
    address = _value_or_missing(fields, 'property_address')
    property_type = _value_or_missing(fields, 'property_type') or _value_or_missing(fields, 'lease_type') or 'Commercial'
    lease_type = _value_or_missing(fields, 'lease_type') or property_type
    rent = _format_inr_amount(_value_or_missing(fields, 'rent_amount'))
    start = _value_or_missing(fields, 'lease_start_date')
    end = _value_or_missing(fields, 'lease_end_date')
    payment_mode = _value_or_missing(fields, 'payment_mode')
    payment_due = _value_or_missing(fields, 'payment_due_date')
    deposit = _format_inr_amount(_value_or_missing(fields, 'security_deposit'))
    governing_law = _format_governing_law_text(_value_or_missing(fields, 'governing_law'))
    late_payment_penalty = _value_or_missing(fields, 'late_payment_penalty') or _value_or_missing(fields, 'late_fee')
    maintenance = _value_or_missing(fields, 'maintenance_responsibility')
    utilities = _value_or_missing(fields, 'utility_charges')
    dispute_resolution = _value_or_missing(fields, 'dispute_resolution')
    lease_title = f"{property_type.upper()} LEASE AGREEMENT"
    
    lines = [
        lease_title,
        "",
        f"This {lease_type} Lease Agreement (\"Lease\") is entered into as of the date of execution, between {landlord} (\"Landlord\"), and {tenant} (\"Tenant\").",
        "",
        "WHEREAS, Landlord desires to lease to Tenant, and Tenant desires to lease from Landlord, certain property upon the terms and conditions herein;",
        "",
        "NOW, THEREFORE, in consideration of the mutual covenants and agreements herein, the parties agree as follows:",
        "",
        "1. PROPERTY DESCRIPTION",
        f"Landlord hereby leases to Tenant, and Tenant hereby leases from Landlord, the {property_type.lower()} premises (\"Premises\") commonly known as:",
        "",
        address,
        "",
        "2. LEASE TERM",
        f"a) **Commencement Date:** {start}",
        "",
        f"b) **Expiration Date:** {end}",
        "",
        "c) The Lease term shall commence on the Commencement Date and expire at 11:59 PM on the Expiration Date. Upon expiration, the Lease shall terminate unless renewed in writing by both parties.",
        "",
        "3. RENT AND PAYMENT TERMS",
        f"a) **Base Rent:** Tenant shall pay Landlord monthly rent of {rent}, due on or before the {payment_due} day of each month.",
        "",
        f"b) **Payment Mode:** Rent shall be paid through {payment_mode} or such other mode as agreed in writing by the parties.",
        "",
        f"c) **Late Payment Penalty / Interest:** Rent not received within five (5) days of the due date shall attract {late_payment_penalty or 'interest at 2% per month on overdue rent'} until paid.",
        "",
        f"d) **Security Deposit:** Tenant shall deposit with Landlord a security deposit of {deposit} to secure performance of all lease obligations.",
        "",
        "4. PERMITTED USE",
        "The Premises shall be used solely for lawful commercial purposes as agreed upon by the parties and for no other purpose without Landlord's prior written consent.",
        "",
        "5. MAINTENANCE AND REPAIRS",
    ]
    
    if maintenance:
        lines.append(f"Maintenance responsibilities shall be as follows: {maintenance}")
    else:
        lines.extend([
            "a) Landlord shall maintain the roof, foundation, structural elements, parking areas, and common areas.",
            "",
            "b) Tenant shall maintain the interior of the Premises, including HVAC units, lighting fixtures, flooring, and walls.",
            "",
            "c) Tenant shall keep the Premises clean, sanitary, and in good condition.",
        ])
    
    lines.extend([
        "",
        "6. UTILITIES AND SERVICES",
    ])
    
    if utilities:
        lines.append(f"Utility charges and service responsibilities: {utilities}")
    else:
        lines.extend([
            "Tenant shall be responsible for payment of: electricity, gas, water, sewer, waste removal, and telecommunications services. Landlord shall maintain common area utilities.",
        ])
    
    lines.extend([
        "",
        "7. INSURANCE AND INDEMNIFICATION",
        f"a) Tenant shall maintain comprehensive general liability insurance with a minimum coverage of ₹10,00,000 (or such higher amount as mutually agreed in writing).",
        "",
        "b) Tenant shall indemnify and hold Landlord harmless from any claims, damages, or losses arising from Tenant's use or occupancy of the Premises.",
        "",
        "c) Tenant shall provide Landlord with proof of insurance within thirty (30) days of lease commencement.",
        "",
        "8. ASSIGNMENT AND SUBLETTING",
        "Tenant shall not assign this Lease or sublet any portion of the Premises without Landlord's prior written consent, which shall not be unreasonably withheld or delayed. Any unauthorized assignment or subletting shall constitute a material default.",
        "",
        "9. TENANT IMPROVEMENTS",
        "a) Tenant may make non-structural improvements with Landlord's written consent.",
        "",
        "b) All improvements shall be done in compliance with applicable building codes and with licensed contractors.",
        "",
        "c) Upon lease termination, Tenant shall restore the Premises to their original condition, reasonable wear and tear excepted.",
        "",
        "10. LANDLORD'S RIGHT OF ENTRY",
        "Landlord may enter the Premises for inspections, repairs, and emergency purposes upon twenty-four (24) hours' notice (except in emergencies where immediate entry is necessary).",
        "",
        "11. DEFAULT AND REMEDIES",
        "If Tenant fails to pay rent or breaches any material term of this Lease and fails to cure within fifteen (15) days of written notice, Landlord may pursue eviction and recovery of all rent due plus damages.",
        "",
        "12. COMPLIANCE WITH LAW",
        "Tenant shall comply with all federal, state, and local laws, codes, and regulations applicable to the Premises and Tenant's use thereof.",
        "",
        "13. SECURITY DEPOSIT RETURN",
        "Upon lease termination and Tenant's vacation of the Premises, Landlord shall return the Security Deposit within forty-five (45) days, less any deductions for unpaid rent, damages beyond normal wear and tear, or unpaid utilities.",
        "",
        "14. DISPUTE RESOLUTION",
        f"Any dispute arising out of or in connection with this Lease shall be resolved through {dispute_resolution if dispute_resolution else 'good-faith negotiation, followed by mediation, and then arbitration if unresolved'}.",
        "",
        "15. GOVERNING LAW",
        f"This Lease shall be governed by and construed in accordance with the laws of {governing_law}.",
        "",
        "16. ENTIRE AGREEMENT",
        "This Lease constitutes the entire agreement between the parties and supersedes all prior negotiations and agreements.",
        "",
        "IN WITNESS WHEREOF, the parties have executed this Lease.",
        "",
        "LANDLORD:",
        f"{landlord}",
        "",
        "By: ___________________________",
        "Authorized Signature",
        "",
        "Name: _________________________",
        "Title: __________________________",
        "Date: ___________________________",
        "",
        "TENANT:",
        f"{tenant}",
        "",
        "By: ___________________________",
        "Authorized Signature",
        "",
        "Name: _________________________",
        "Title: __________________________",
        "Date: ___________________________",
    ])

    return "\n".join(lines).strip()


def _purchase_template(fields: dict) -> str:
    """Professional Property Purchase Agreement template with legal formatting."""
    buyer = _value_or_missing(fields, 'buyer_name')
    seller = _value_or_missing(fields, 'seller_name')
    property_address = _value_or_missing(fields, 'property_address')
    price = _value_or_missing(fields, 'purchase_price')
    bank_payment_details = _value_or_missing(fields, 'bank_payment_details')
    closing_date = _value_or_missing(fields, 'closing_date')
    earnest_money = _value_or_missing(fields, 'earnest_money')
    arbitration_jurisdiction = _value_or_missing(fields, 'arbitration_jurisdiction')
    title_examination = _value_or_missing(fields, 'title_examination_period')
    inspection_days = _value_or_missing(fields, 'inspection_period')
    financing = _value_or_missing(fields, 'financing_contingency')
    financing_procedure = _value_or_missing(fields, 'financing_contingency_procedure')
    warranty = _value_or_missing(fields, 'warranty')
    warranty_period = _value_or_missing(fields, 'warranty_period')
    refund_policy = _value_or_missing(fields, 'refund_policy')
    late_penalty = _value_or_missing(fields, 'late_penalty')
    inspection_clause = _value_or_missing(fields, 'inspection_clause')
    closing_costs_allocation = _value_or_missing(fields, 'closing_costs_allocation')
    failed_title_consequences = _value_or_missing(fields, 'failed_title_exam_consequences')
    liability_terms = _value_or_missing(fields, 'liability_terms')
    dispute_resolution = _value_or_missing(fields, 'dispute_resolution')
    governing_law = _value_or_missing(fields, 'governing_law')

    def _num(v: str):
        try:
            return float(str(v).replace(',', '').strip())
        except Exception:
            return None

    def _period_business_days(v: str, default_text: str) -> str:
        text = str(v or '').strip()
        if not text:
            return default_text
        if re.search(r"day|month|year|week", text, flags=re.IGNORECASE):
            return text
        if text.isdigit():
            return f"{text} business days"
        return text

    price_num = _num(price)
    earnest_num = _num(earnest_money)
    remaining_balance = None
    if price_num is not None and earnest_num is not None:
        remaining_balance = max(price_num - earnest_num, 0)

    title_examination_text = _period_business_days(title_examination, '10 business days')
    inspection_days_text = _period_business_days(inspection_days, '10 business days')
    
    lines = [
        "PROPERTY PURCHASE AGREEMENT",
        "",
        f"This Property Purchase Agreement (\"Agreement\") is entered into as of the date of execution between {seller} (\"Seller\"), and {buyer} (\"Buyer\").",
        "",
        "WHEREAS, Seller desires to sell, and Buyer desires to purchase, certain property on the terms and conditions set forth herein;",
        "",
        "NOW, THEREFORE, in consideration of the mutual covenants and agreements herein, the parties agree as follows:",
        "",
        "1. PROPERTY DESCRIPTION",
        "Seller agrees to sell and Buyer agrees to purchase the real property and improvements described as follows:",
        "",
        property_address,
        "",
        "Including all fixtures, equipment, and improvements that are part of the property (\"Property\").",
        "",
        "2. PURCHASE PRICE AND PAYMENT",
        f"a) **Total Purchase Price:** The parties agree that the total purchase price for the Property shall be {price} (\"Purchase Price\").",
        "",
        f"b) **Earnest Money Deposit:** Buyer shall deposit {earnest_money} with a neutral third party escrow holder as earnest money (\"Earnest Money\") within three (3) business days of execution.",
        "",
        f"c) **Remaining Balance:** The remaining balance of {remaining_balance if remaining_balance is not None else '[Total Purchase Price minus Earnest Money]'} shall be paid at closing by cashier's check or wire transfer.",
        "",
        f"d) **Bank / Payment Details:** Buyer shall remit funds only to the following designated payment destination: {bank_payment_details}.",
        "",
        "3. FINANCING CONTINGENCY",
    ]
    
    if financing:
        lines.append(f"Financing contingency details: {financing}")
        lines.extend([
            "",
            f"Financing contingency procedure: {financing_procedure}",
        ])
    else:
        lines.extend([
            "a) This Agreement is contingent upon Buyer obtaining financing in an amount sufficient to complete the purchase on commercially reasonable terms.",
            "",
            "b) Buyer shall make application for financing within five (5) business days and shall diligently pursue loan approval.",
            "",
            "c) Buyer shall provide Seller with proof of loan application and status within ten (10) days.",
            "",
            "d) If financing is not approved within forty-five (45) days, either party may terminate this Agreement upon written notice.",
            "",
            f"e) Financing contingency procedure: {financing_procedure}",
        ])
    
    lines.extend([
        "",
        "4. TITLE EXAMINATION AND INSURANCE",
    ])
    
    if title_examination:
        lines.extend([
            f"Title examination period: {title_examination_text}",
            "",
            f"Consequences of failed title examination: {failed_title_consequences}",
        ])
    else:
        lines.extend([
            "a) Buyer shall have ten (10) business days (\"Title Examination Period\") to examine the title to the Property.",
            "",
            "b) Seller shall provide a commitment for an owner's title policy insuring the Property for the full purchase price.",
            "",
            "c) All title defects shall be cured by Seller at Seller's expense prior to closing.",
            "",
            f"d) Consequences of failed title examination: {failed_title_consequences}",
        ])
    
    lines.extend([
        "",
        "5. INSPECTION AND APPRAISAL CONTINGENCY",
    ])
    
    if inspection_days:
        lines.extend([
            f"Inspection period: {inspection_days_text}",
            "",
            f"Inspection and acceptance criteria: {inspection_clause}",
        ])
    else:
        lines.extend([
            "a) Buyer shall have ten (10) business days (\"Inspection Period\") to conduct inspections of the Property, including structural, electrical, plumbing, HVAC, and pest inspections.",
            "",
            "b) Buyer shall provide written notice of inspection results within the Inspection Period.",
            "",
            "c) If material defects are discovered, Buyer may request repair or price reduction. Seller shall have five (5) days to respond.",
            "",
            "d) Buyer shall obtain an appraisal at Buyer's expense. If appraisal is below Purchase Price, either party may terminate this Agreement.",
            "",
            f"e) Inspection and acceptance criteria: {inspection_clause}",
        ])
    
    lines.extend([
        "",
        "6. PROPERTY CONDITION AND MAINTENANCE",
        f"a) Seller warranty and representations: {warranty}",
        "",
        f"b) Warranty period and scope: {warranty_period}, covering hidden defects in title/structure/compliance discovered within the stated period subject to documented notice.",
        "",
        "c) Seller shall maintain the Property in its current condition until closing.",
        "",
        "d) Seller shall remove all personal property and debris from the Property prior to closing.",
        "",
        "7. SELLER DISCLOSURES AND REPRESENTATIONS",
        "a) Seller represents that there are no structural, mechanical, or environmental defects known to Seller.",
        "",
        "b) Seller shall provide all required disclosures as required by law within the prescribed time period.",
        "",
        "c) Seller shall disclose any pending litigation, code violations, or HOA requirements.",
        "",
        "8. RISK OF LOSS",
        "Risk of loss shall remain with Seller until closing. If the Property is damaged prior to closing, Buyer may terminate this Agreement and recover the Earnest Money, or Buyer may proceed and deduct repair costs from the Purchase Price.",
        "",
        "9. POSSESSION AND CLOSING",
        f"a) **Closing Date:** Closing shall occur on or before {closing_date} (\"Closing Date\").",
        "",
        "b) **Possession:** Buyer shall take possession of the Property at closing upon payment of the Purchase Price.",
        "",
        f"c) **Late Delivery Penalty:** If Seller fails to complete delivery/closing obligations by the Closing Date without lawful excuse, Seller shall pay {late_penalty} (calculated on Purchase Price) until cure.",
        "",
        "10. CLOSING COSTS AND PRORATIONS",
        f"a) Closing costs allocation: {closing_costs_allocation}",
        "",
        "b) Rent, if applicable, shall be prorated based on actual collection.",
        "",
        "c) All insurance policies and other prepaid items shall transfer to Buyer.",
        "",
        "11. SELLER'S OBLIGATIONS AT CLOSING",
        "a) Deliver executed deed to the Property.",
        "",
        "b) Deliver all title documents and insurance policies.",
        "",
        "c) Deliver keys and provide access to the Property.",
        "",
        "d) Provide affidavit of title if required by title company.",
        "",
        "12. BUYER'S OBLIGATIONS AT CLOSING",
        "a) Pay the remaining balance of the Purchase Price.",
        "",
        "b) Execute all closing documents.",
        "",
        "c) Provide proof of insurance as required.",
        "",
        "13. DEFAULT AND REMEDIES",
        "If either party fails to perform any material obligation and fails to cure within ten (10) days of written notice, the non-breaching party may pursue specific performance, obtain damages, or terminate this Agreement.",
        "",
        "14. DISPUTE RESOLUTION, LIABILITY, AND INDEMNITY",
        f"Dispute mechanism: {dispute_resolution if dispute_resolution else 'good-faith negotiation, followed by arbitration'}.",
        "",
        f"Arbitration seat and jurisdiction: {arbitration_jurisdiction}.",
        "",
        f"Liability and indemnity framework: {liability_terms}",
        "",
        "16. GOVERNING LAW",
        f"This Agreement shall be governed by and construed in accordance with the laws of {governing_law}.",
        "",
        "17. REFUND AND CANCELLATION",
        f"Refund and cancellation policy: {refund_policy}",
        "",
        "18. ENTIRE AGREEMENT",
        "This Agreement constitutes the entire agreement between the parties and supersedes all prior negotiations and agreements.",
        "",
        "IN WITNESS WHEREOF, the parties have executed this Agreement.",
        "",
        "SELLER:",
        f"{seller}",
        "",
        "By: ___________________________",
        "Authorized Signature",
        "",
        "Name: _________________________",
        "Title: __________________________",
        "Date: ___________________________",
        "",
        "BUYER:",
        f"{buyer}",
        "",
        "By: ___________________________",
        "Authorized Signature",
        "",
        "Name: _________________________",
        "Title: __________________________",
        "Date: ___________________________",
    ])

    return "\n".join(lines).strip()


def generate_draft_from_text(text: str, goal: str = "Draft an NDA based on the provided document") -> str:
    """Generate a draft from raw text. Uses remote LLM if available, otherwise a template fallback."""
    context = f"Document:\n{(text[:2000] + '...') if len(text) > 2000 else text}"

    if _USE_REMOTE and _llm is not None and _prompt is not None:
        prompt_text = _prompt.format(context=context, goal=goal)
        try:
            out = _llm.invoke(prompt_text)
            return out.strip()
        except Exception:
            pass

    # Fallback: use NDA template as default for raw text
    fields = {'party_a': '[Party 1]', 'party_b': '[Party 2]', 
              'agreement_date': '[Date]', 'duration': '2', 'purpose': goal}
    return _nda_template(fields)


def _build_requirements_schedule(fields: dict) -> str:
    """Build a normalized section containing all submitted requirement values."""
    lines = []
    for key, raw_value in fields.items():
        if raw_value is None:
            continue
        value = str(raw_value).strip()
        if not value:
            continue
        label = key.replace('_', ' ').title()
        lines.append(f"- {label}: {value}")

    if not lines:
        return ""

    return "\n\nSCHEDULE A - USER PROVIDED REQUIREMENTS\n" + "\n".join(lines)


def generate_draft_from_fields(contract_type: str, fields: dict, goal: Optional[str] = None) -> str:
    """Generate a draft based on a contract type and structured fields."""
    # Normalize fields so templates and schedule receive clean values.
    normalized_fields = {
        k: (str(v).strip() if v is not None else "")
        for k, v in fields.items()
    }

    # For structured fields, use deterministic templates to preserve exact values.
    if contract_type == 'nda':
        draft_text = _nda_template(normalized_fields)
    elif contract_type == 'employment':
        draft_text = _employment_template(normalized_fields)
    elif contract_type == 'service':
        draft_text = _service_template(normalized_fields)
    elif contract_type == 'partnership':
        draft_text = _partnership_template(normalized_fields)
    elif contract_type == 'lease':
        draft_text = _lease_template(normalized_fields)
    elif contract_type == 'purchase':
        draft_text = _purchase_template(normalized_fields)
    else:
        # Default to NDA if unknown type
        draft_text = _nda_template(normalized_fields)

    contextual = _derive_contextual_provisions(contract_type, normalized_fields)
    draft_text = _merge_contextual_provisions(contract_type, draft_text, contextual)
    draft_text = _replace_unresolved_placeholders(draft_text)
    draft_text = _clean_generated_contract(draft_text)
    return draft_text


def generate_draft_from_file(file_path: str, goal: str = "Draft an NDA based on the provided document") -> str:
    """Extract text from a file and generate a draft."""
    try:
        from utils.extract_text import extract_text_from_file
        text, err = extract_text_from_file(file_path)
        if err:
            return f"Error extracting text: {err}"
    except Exception:
        return "Extraction utilities not available. Provide raw text instead."

    return generate_draft_from_text(text, goal=goal)


def detect_contract_type_from_requirements(requirements: str) -> str:
    """Detect the contract type based on user requirements text."""
    requirements_lower = requirements.lower()
    
    # Keywords for each contract type
    nda_keywords = ['confidentiality', 'confidential', 'nda', 'disclosure', 'secret', 'proprietary', 'keep secret']
    employment_keywords = ['employment', 'employee', 'salary', 'position', 'hire', 'work', 'benefits', 'employment agreement', 'job']
    service_keywords = ['service', 'provider', 'scope', 'deliverable', 'project', 'fee', 'payment', 'service agreement', 'contractor']
    partnership_keywords = ['partnership', 'partner', 'business', 'equity', 'profit', 'venture', 'joint', 'capital']
    lease_keywords = ['lease', 'property', 'rent', 'landlord', 'tenant', 'building', 'commercial', 'space', 'square feet']
    purchase_keywords = ['purchase', 'buy', 'sell', 'sale', 'agreement', 'price', 'buyer', 'seller', 'item', 'asset']
    
    # Count keyword matches
    scores = {
        'nda': sum(1 for kw in nda_keywords if kw in requirements_lower),
        'employment': sum(1 for kw in employment_keywords if kw in requirements_lower),
        'service': sum(1 for kw in service_keywords if kw in requirements_lower),
        'partnership': sum(1 for kw in partnership_keywords if kw in requirements_lower),
        'lease': sum(1 for kw in lease_keywords if kw in requirements_lower),
        'purchase': sum(1 for kw in purchase_keywords if kw in requirements_lower),
    }
    
    # Return the contract type with the highest score
    detected_type = max(scores, key=scores.get)
    return detected_type if scores[detected_type] > 0 else 'nda'


def extract_fields_from_requirements(requirements: str, contract_type: str) -> dict:
    """Extract relevant fields from user requirements based on contract type."""
    import re

    fields = {}

    def extract_date() -> str:
        patterns = [
            r'(?:January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+\d{1,2},?\s+\d{4}',
            r'\d{1,2}/\d{1,2}/\d{4}',
            r'\d{4}-\d{2}-\d{2}',
        ]
        for pattern in patterns:
            match = re.search(pattern, requirements, re.IGNORECASE)
            if match:
                return match.group(0).strip()
        return ""

    def extract_number(pattern_str: str) -> str:
        match = re.search(r'\b(\d+)\s*(?:' + pattern_str + r')?', requirements.lower())
        return match.group(1).strip() if match else ""

    all_names = re.findall(
        r'\b([A-Z][a-zA-Z]+(?:\s+[A-Z][a-zA-Z]+)*(?:\s+(?:Corp|Inc|LLC|Ltd|Company|Partners|Group))?)\b',
        requirements,
    )

    if contract_type == 'nda':
        fields['party_a'] = all_names[0] if len(all_names) > 0 else ""
        fields['party_b'] = all_names[1] if len(all_names) > 1 else ""
        fields['agreement_date'] = extract_date()
        fields['duration'] = extract_number(r'years?')
        fields['purpose'] = find_value_context([
            r'(?:covering|regarding|about|for):\s*([^,.\n]{8,140})',
            r'(?:covering|regarding|about|for)\s+([^,.\n]{8,140})',
        ], requirements, "")

    elif contract_type == 'employment':
        fields['employer_name'] = all_names[0] if len(all_names) > 0 else ""
        emp_match = re.search(r'(?:for|as)\s+([A-Z][a-z]+\s+[A-Z][a-z]+)', requirements)
        fields['employee_name'] = emp_match.group(1).strip() if emp_match else (all_names[1] if len(all_names) > 1 else "")
        pos_match = re.search(r'(?:as|position|role):\s*([^,.\n]{5,80})', requirements, re.IGNORECASE)
        fields['job_title'] = pos_match.group(1).strip() if pos_match else ""
        fields['start_date'] = extract_date()
        sal_match = re.search(r'(?:salary|pay|compensation|earning):\s*\$?([\d,]+)', requirements, re.IGNORECASE)
        fields['salary'] = ("$" + sal_match.group(1).strip()) if sal_match else ""
        ben_match = re.search(r'(?:benefit|include):\s*([^.\n]{10,220})', requirements, re.IGNORECASE)
        fields['benefits'] = ben_match.group(1).strip() if ben_match else ""

    elif contract_type == 'service':
        fields['service_provider'] = all_names[0] if len(all_names) > 0 else ""
        fields['client_name'] = all_names[1] if len(all_names) > 1 else ""
        scope_match = re.search(r'(?:scope|services|work):\s*([^,.\n]{10,180})', requirements, re.IGNORECASE)
        fields['service_description'] = scope_match.group(1).strip() if scope_match else ""
        fee_match = re.search(r'(?:fee|cost|price|worth):\s*\$?([\d,]+)', requirements, re.IGNORECASE)
        fields['payment_amount'] = ("$" + fee_match.group(1).strip()) if fee_match else ""
        time_match = re.search(r'(?:timeline|deadline|delivery|deliver):\s*([^,.\n]{5,80})', requirements, re.IGNORECASE)
        fields['end_date'] = time_match.group(1).strip() if time_match else ""
        pay_match = re.search(r'(?:payment\s+terms|payment):\s*([^,.\n]{10,140})', requirements, re.IGNORECASE)
        fields['payment_schedule'] = pay_match.group(1).strip() if pay_match else ""

    elif contract_type == 'partnership':
        between_match = re.search(r'between\s+([A-Z][a-zA-Z]+(?:\s+[A-Z][a-zA-Z]+)*)\s+and\s+([A-Z][a-zA-Z]+(?:\s+[A-Z][a-zA-Z]+)*)', requirements)
        if between_match:
            fields['partner_1_name'] = between_match.group(1).strip()
            fields['partner_2_name'] = between_match.group(2).strip()
        else:
            fields['partner_1_name'] = all_names[0] if len(all_names) > 0 else ""
            fields['partner_2_name'] = all_names[1] if len(all_names) > 1 else ""

        business_name_match = re.search(r'(?:business\s+called|named)\s+([^,.\n]{3,120})', requirements, re.IGNORECASE)
        fields['business_name'] = business_name_match.group(1).strip() if business_name_match else (all_names[2] if len(all_names) > 2 else "")
        fields['start_date'] = find_value_context([
            r'(?:effective\s+date|starting)\s*:?\s*((?:January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+\d{1,2},?\s+\d{4}|\d{1,2}/\d{1,2}/\d{4}|\d{4}-\d{2}-\d{2})',
        ], requirements, "")
        purpose_match = re.search(r'(?:business\s+purpose|purpose):\s*([^,.\n]{8,180})', requirements, re.IGNORECASE)
        fields['business_purpose'] = purpose_match.group(1).strip() if purpose_match else ""
        
        capital_match = re.search(r'(?:capital contributions?|capital):\s*([^\n]{8,300})', requirements, re.IGNORECASE)
        if capital_match:
            # Try to split capital between partners
            cap_text = capital_match.group(1).strip()
            cap_amounts = re.findall(r'\$?([\d,]+)', cap_text)
            fields['capital_partner_1'] = cap_amounts[0] if len(cap_amounts) > 0 else ""
            fields['capital_partner_2'] = cap_amounts[1] if len(cap_amounts) > 1 else ""
        
        equity_match = re.search(r'(?:equity\s*split|equity|split):\s*([^,.\n]{3,60})', requirements, re.IGNORECASE)
        if equity_match:
            # Try to extract percentages
            equity_text = equity_match.group(1).strip()
            percentages = re.findall(r'(\d+)\s*%', equity_text)
            fields['profit_ratio_partner_1'] = percentages[0] if len(percentages) > 0 else ""
            fields['profit_ratio_partner_2'] = percentages[1] if len(percentages) > 1 else ""
        
        roles_match = re.search(r'(?:roles?\s+and\s+responsibilities|responsibilities):\s*([^\n]{8,400})', requirements, re.IGNORECASE)
        if roles_match:
            roles_text = roles_match.group(1).strip()
            # Try to split roles by "and"
            role_parts = re.split(r'\s+and\s+', roles_text, maxsplit=1)
            fields['roles_partner_1'] = role_parts[0].strip() if len(role_parts) > 0 else ""
            fields['roles_partner_2'] = role_parts[1].strip() if len(role_parts) > 1 else ""
        
        dispute_match = re.search(r'(?:dispute\s+resolution):\s*([^\n]{5,220})', requirements, re.IGNORECASE)
        fields['dispute_resolution'] = dispute_match.group(1).strip() if dispute_match else ""
        governing_law_match = re.search(r'(?:governing\s+law):\s*([^\n]{3,180})', requirements, re.IGNORECASE)
        fields['governing_law'] = governing_law_match.group(1).strip() if governing_law_match else ""

    elif contract_type == 'lease':
        fields['landlord_name'] = all_names[0] if len(all_names) > 0 else ""
        fields['tenant_name'] = all_names[1] if len(all_names) > 1 else ""
        addr_match = re.search(r'(?:address|property|located):\s*([^,.\n]{10,120})', requirements, re.IGNORECASE)
        fields['property_address'] = addr_match.group(1).strip() if addr_match else ""
        rent_match = re.search(r'(?:rent|monthly):\s*\$?([\d,]+)', requirements, re.IGNORECASE)
        fields['rent_amount'] = ("$" + rent_match.group(1).strip()) if rent_match else ""
        fields['lease_start_date'] = extract_date()
        term_match = re.search(r'(?:term|lease):\s*(\d+)\s*years?', requirements, re.IGNORECASE)
        if term_match:
            # Calculate end date from term (approximate)
            fields['lease_end_date'] = term_match.group(1).strip() + " years from start"

    elif contract_type == 'purchase':
        fields['seller_name'] = all_names[0] if len(all_names) > 0 else ""
        fields['buyer_name'] = all_names[1] if len(all_names) > 1 else ""
        item_match = re.search(r'(?:item|property|asset|purchase\s+of):\s*([^,.\n]{10,180})', requirements, re.IGNORECASE)
        fields['item_description'] = item_match.group(1).strip() if item_match else ""
        price_match = re.search(r'(?:price|cost|amount|worth):\s*\$?([\d,]+)', requirements, re.IGNORECASE)
        fields['price'] = ("$" + price_match.group(1).strip()) if price_match else ""
        fields['delivery_date'] = extract_date()
        method_match = re.search(r'(?:payment|method|via):\s*([^,.\n]{5,80})', requirements, re.IGNORECASE)
        fields['payment_terms'] = method_match.group(1).strip() if method_match else ""

    return fields


def find_value_context(patterns, text, default=""):
    """Helper function to extract context from text."""
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            value = match.group(1).strip() if match.groups() else match.group(0).strip()
            value = value.strip('.,;:\'"')
            if value and len(value) > 1:
                return value
    return default


def generate_contract_from_requirements(requirements: str) -> dict:
    """
    Generate a complete contract from user requirements.
    Automatically detects contract type and extracts necessary fields.
    
    Args:
        requirements: User's description of contract requirements
    
    Returns:
        dict with keys 'contract_type', 'fields', 'content'
    """
    # Detect contract type
    contract_type = detect_contract_type_from_requirements(requirements)
    
    # Extract fields
    fields = extract_fields_from_requirements(requirements, contract_type)

    # Validate required fields before generating.
    missing_required_fields = get_missing_required_fields(contract_type, fields)
    if missing_required_fields:
        return {
            'contract_type': contract_type,
            'contract_name': CONTRACT_TYPES[contract_type]['name'],
            'fields': fields,
            'missing_required_fields': missing_required_fields,
            'content': ''
        }
    
    # Generate contract content
    content = generate_draft_from_fields(contract_type, fields, goal=f"Create a {CONTRACT_TYPES[contract_type]['name']} based on user requirements")
    
    return {
        'contract_type': contract_type,
        'contract_name': CONTRACT_TYPES[contract_type]['name'],
        'fields': fields,
        'missing_required_fields': [],
        'content': content
    }


if __name__ == "__main__":
    # Quick local test
    sample_fields = {
        'disclosing_party': 'Acme Corp',
        'receiving_party': 'Tech Innovations LLC',
        'effective_date': 'January 1, 2025',
        'term_years': '2'
    }
    print(generate_draft_from_fields('nda', sample_fields))
