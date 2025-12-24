import os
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

# Contract type definitions with required fields and descriptions
CONTRACT_TYPES = {
    'nda': {
        'name': 'Non-Disclosure Agreement (NDA)',
        'fields': [
            {'name': 'disclosing_party', 'label': 'Disclosing Party Name', 'placeholder': 'e.g., Acme Corp'},
            {'name': 'receiving_party', 'label': 'Receiving Party Name', 'placeholder': 'e.g., Tech Innovations LLC'},
            {'name': 'effective_date', 'label': 'Effective Date', 'placeholder': 'e.g., January 1, 2025'},
            {'name': 'term_years', 'label': 'Confidentiality Period (years)', 'placeholder': 'e.g., 2'},
            {'name': 'disclosure_context', 'label': 'Purpose of Disclosure', 'placeholder': 'e.g., Merger discussion, Product evaluation'},
        ]
    },
    'employment': {
        'name': 'Employment Agreement',
        'fields': [
            {'name': 'employer', 'label': 'Employer Name', 'placeholder': 'e.g., XYZ Corporation'},
            {'name': 'employee', 'label': 'Employee Full Name', 'placeholder': 'e.g., John Doe'},
            {'name': 'position', 'label': 'Job Position/Title', 'placeholder': 'e.g., Senior Software Engineer'},
            {'name': 'start_date', 'label': 'Start Date', 'placeholder': 'e.g., February 1, 2025'},
            {'name': 'salary', 'label': 'Annual Salary', 'placeholder': 'e.g., $150,000'},
            {'name': 'benefits', 'label': 'Benefits (comma-separated)', 'placeholder': 'e.g., Health insurance, 401k, 20 PTO days'},
        ]
    },
    'service': {
        'name': 'Service Agreement',
        'fields': [
            {'name': 'service_provider', 'label': 'Service Provider Name', 'placeholder': 'e.g., Creative Design Studio'},
            {'name': 'client', 'label': 'Client Name', 'placeholder': 'e.g., Marketing Corp Inc'},
            {'name': 'scope', 'label': 'Scope of Services', 'placeholder': 'e.g., Logo design, branding package, 3 rounds of revisions'},
            {'name': 'fee', 'label': 'Total Fee', 'placeholder': 'e.g., $5,000'},
            {'name': 'timeline', 'label': 'Project Timeline/Delivery Date', 'placeholder': 'e.g., 30 days from signing'},
            {'name': 'payment_terms', 'label': 'Payment Terms', 'placeholder': 'e.g., 50% upfront, 50% on delivery'},
        ]
    },
    'partnership': {
        'name': 'Partnership Agreement',
        'fields': [
            {'name': 'partner1', 'label': 'First Partner Name', 'placeholder': 'e.g., Alice Johnson'},
            {'name': 'partner2', 'label': 'Second Partner Name', 'placeholder': 'e.g., Bob Smith'},
            {'name': 'business_name', 'label': 'Business/Partnership Name', 'placeholder': 'e.g., Tech Ventures LLC'},
            {'name': 'business_purpose', 'label': 'Business Purpose', 'placeholder': 'e.g., Software development consulting'},
            {'name': 'equity_split', 'label': 'Equity Split (%)', 'placeholder': 'e.g., 50/50 or 60/40'},
            {'name': 'capital_contribution', 'label': 'Capital Contributions', 'placeholder': 'e.g., Partner 1: $50,000, Partner 2: $50,000'},
        ]
    },
    'lease': {
        'name': 'Lease Agreement (Commercial)',
        'fields': [
            {'name': 'landlord', 'label': 'Landlord/Property Owner', 'placeholder': 'e.g., Property Holdings LLC'},
            {'name': 'tenant', 'label': 'Tenant Name', 'placeholder': 'e.g., ABC Trading Company'},
            {'name': 'property_address', 'label': 'Property Address', 'placeholder': 'e.g., 123 Business St, Suite 400, New York, NY'},
            {'name': 'square_footage', 'label': 'Square Footage', 'placeholder': 'e.g., 5,000 sq ft'},
            {'name': 'monthly_rent', 'label': 'Monthly Rent', 'placeholder': 'e.g., $5,000'},
            {'name': 'lease_term', 'label': 'Lease Term (years)', 'placeholder': 'e.g., 3'},
            {'name': 'start_date', 'label': 'Lease Start Date', 'placeholder': 'e.g., March 1, 2025'},
        ]
    },
    'purchase': {
        'name': 'Purchase Agreement',
        'fields': [
            {'name': 'seller', 'label': 'Seller Name', 'placeholder': 'e.g., John Smith'},
            {'name': 'buyer', 'label': 'Buyer Name', 'placeholder': 'e.g., Jane Doe'},
            {'name': 'item_description', 'label': 'Item/Property Description', 'placeholder': 'e.g., 2019 Toyota Camry, VIN: XXXX, or Business assets of XYZ Corp'},
            {'name': 'purchase_price', 'label': 'Purchase Price', 'placeholder': 'e.g., $25,000'},
            {'name': 'closing_date', 'label': 'Closing/Delivery Date', 'placeholder': 'e.g., January 31, 2025'},
            {'name': 'payment_method', 'label': 'Payment Method', 'placeholder': 'e.g., Wire transfer, cashier\'s check'},
            {'name': 'condition', 'label': 'Condition', 'placeholder': 'e.g., As-is, fully functional, inspection allowed'},
        ]
    },
}


def _nda_template(fields: dict) -> str:
    """Professional NDA template."""
    disclosing = fields.get('disclosing_party', '[Disclosing Party]')
    receiving = fields.get('receiving_party', '[Receiving Party]')
    effective = fields.get('effective_date', '[Effective Date]')
    term = fields.get('term_years', '2')
    context = fields.get('disclosure_context', 'Business discussion')
    
    return f"""
NON-DISCLOSURE AGREEMENT (NDA)

THIS AGREEMENT is entered into as of {effective} ("Effective Date"), between {disclosing} ("Disclosing Party") and {receiving} ("Receiving Party").

WHEREAS, the Disclosing Party possesses certain confidential and proprietary information; and

WHEREAS, the parties wish to enter into discussions regarding {context}; and

WHEREAS, the parties desire to protect the confidentiality of information to be exchanged.

NOW, THEREFORE, in consideration of the mutual covenants herein, the parties agree as follows:

1. CONFIDENTIAL INFORMATION
"Confidential Information" means any and all non-public, proprietary information disclosed by Disclosing Party to Receiving Party, whether orally, visually, in writing, or electronically, including but not limited to trade secrets, business plans, financial information, technical data, customer lists, and strategic plans. Confidential Information shall not include information that: (a) is or becomes publicly available through no breach of this Agreement; (b) was rightfully known to Receiving Party prior to disclosure; (c) is independently developed without use of Confidential Information; or (d) is rightfully received from a third party without confidentiality obligations.

2. OBLIGATIONS OF RECEIVING PARTY
The Receiving Party agrees to:
   a) Maintain Confidential Information in strict confidence using reasonable care;
   b) Limit access to Confidential Information to employees with a legitimate need-to-know;
   c) Not disclose Confidential Information to third parties without prior written consent;
   d) Use Confidential Information solely for the purpose stated in this Agreement;
   e) Implement reasonable safeguards to prevent unauthorized access or disclosure.

3. PERMITTED DISCLOSURES
Notwithstanding the above, Receiving Party may disclose Confidential Information if required by law, regulation, or court order, provided that Receiving Party gives Disclosing Party prompt written notice to allow Disclosing Party to seek protective measures.

4. TERM AND RETURN OF INFORMATION
This Agreement shall remain in effect for {term} (year(s)) from the Effective Date. Upon termination or earlier request, Receiving Party shall return or destroy all Confidential Information and certify such destruction in writing.

5. REMEDIES
Receiving Party acknowledges that breach of this Agreement may cause irreparable harm for which monetary damages are an inadequate remedy. Accordingly, Disclosing Party shall be entitled to seek injunctive relief in addition to any other remedies available at law or in equity.

6. NO LICENSE OR OBLIGATION
Disclosure of Confidential Information grants no license or right to use it except as expressly authorized. Disclosing Party is not obligated to disclose any information or proceed with the contemplated transaction.

7. NO WARRANTIES
Confidential Information is provided "AS IS" without warranties of any kind, express or implied, including fitness for a particular purpose or non-infringement.

8. ENTIRE AGREEMENT
This Agreement constitutes the entire agreement between the parties regarding the subject matter and supersedes all prior and contemporaneous agreements.

IN WITNESS WHEREOF, the parties have executed this Agreement as of the date first written above.

{disclosing}

By: ___________________________
Name: _________________________
Title: __________________________
Date: ___________________________


{receiving}

By: ___________________________
Name: _________________________
Title: __________________________
Date: ___________________________
""".strip()


def _employment_template(fields: dict) -> str:
    """Professional Employment Agreement template."""
    employer = fields.get('employer', '[Employer]')
    employee = fields.get('employee', '[Employee]')
    position = fields.get('position', '[Position]')
    start = fields.get('start_date', '[Start Date]')
    salary = fields.get('salary', '[Salary]')
    benefits = fields.get('benefits', 'Health insurance, retirement plan')
    
    return f"""
EMPLOYMENT AGREEMENT

THIS EMPLOYMENT AGREEMENT ("Agreement") is entered into as of the date of the last signature below, between {employer}, a [State] corporation ("Company"), and {employee}, an individual ("Employee").

1. POSITION AND DUTIES
The Company hereby employs the Employee, and the Employee accepts employment, in the position of {position}, reporting to [Title of Supervisor]. The Employee shall perform all duties and responsibilities customarily associated with this position and such other duties as may be reasonably assigned.

2. TERM OF EMPLOYMENT
The employment shall commence on {start} ("Start Date") and shall continue on an at-will basis, unless terminated earlier in accordance with the provisions of this Agreement.

3. COMPENSATION
   a) Base Salary: The Company shall pay Employee an annual base salary of {salary}, payable in accordance with Company payroll practices.
   b) Performance Bonus: Employee may be eligible for an annual performance bonus based on achievement of mutually agreed upon goals.

4. BENEFITS
The Employee shall be entitled to the following benefits:
   - {benefits}
   - [Describe other benefits as applicable]
   - Paid time off in accordance with Company policy

5. CONFIDENTIALITY AND INTELLECTUAL PROPERTY
The Employee acknowledges that during employment, they may have access to confidential information and trade secrets. The Employee agrees to:
   a) Maintain the confidentiality of all Company proprietary information;
   b) Assign all work product, inventions, and intellectual property created during employment to the Company;
   c) Return all Company property upon termination.

6. NON-COMPETE AND NON-SOLICITATION
During the term of employment and for [12 months] following termination, the Employee agrees not to:
   a) Engage in any business competitive with the Company within [geographic scope];
   b) Solicit or hire any Company employees;
   c) Solicit or service Company customers/clients.

7. AT-WILL EMPLOYMENT
Employment is at-will, meaning either party may terminate the employment relationship at any time, with or without cause, upon [notice period] written notice.

8. SEVERANCE
Upon termination without cause, Employee shall receive [severance details] in accordance with applicable law.

9. DISPUTE RESOLUTION
Any disputes arising from this Agreement shall be resolved through [arbitration/litigation] in accordance with [applicable law].

10. ENTIRE AGREEMENT
This Agreement constitutes the entire agreement between the parties and supersedes all prior understandings.

IN WITNESS WHEREOF:

COMPANY:
{employer}

By: ___________________________
Name: _________________________
Title: __________________________
Date: ___________________________

EMPLOYEE:

Signature: ___________________________
Print Name: _________________________
Date: ___________________________
""".strip()


def _service_template(fields: dict) -> str:
    """Professional Service Agreement template."""
    provider = fields.get('service_provider', '[Service Provider]')
    client = fields.get('client', '[Client]')
    scope = fields.get('scope', '[Services Description]')
    fee = fields.get('fee', '[Fee]')
    timeline = fields.get('timeline', '[Delivery Timeline]')
    payment = fields.get('payment_terms', '[Payment Terms]')
    
    return f"""
SERVICE AGREEMENT

THIS SERVICE AGREEMENT ("Agreement") is entered into as of [Date], between {provider}, a [business type] ("Service Provider"), and {client} ("Client").

1. SCOPE OF SERVICES
Service Provider agrees to provide the following services ("Services"):
{scope}

2. CONTRACT PRICE AND PAYMENT TERMS
   a) Total Fee: The Client shall pay Service Provider a total fee of {fee} for the Services.
   b) Payment Terms: {payment}
   c) Invoicing: Service Provider shall invoice Client upon [milestones/completion] with payment due within [days].

3. TIMELINE AND DELIVERY
Service Provider shall commence work upon execution of this Agreement and shall deliver the completed Services by {timeline}. Time is of the essence in this Agreement.

4. DELIVERABLES
Service Provider shall deliver the following tangible deliverables:
   - [Specific deliverable 1]
   - [Specific deliverable 2]
   - [Specify final products/outputs]

5. REVISIONS AND CHANGES
Service Provider shall provide [e.g., 3] rounds of revisions at no additional cost. Additional revisions beyond the included rounds shall be billed at $[rate] per hour.

6. REPRESENTATIONS AND WARRANTIES
Service Provider warrants that:
   a) Services will be performed in a professional and timely manner;
   b) Services will comply with all applicable laws;
   c) Deliverables shall not infringe third-party intellectual property rights;
   d) Service Provider has authority to enter into this Agreement.

7. INTELLECTUAL PROPERTY OWNERSHIP
   a) All work product and deliverables created under this Agreement shall be the exclusive property of Client.
   b) Service Provider retains rights to use general methodologies and pre-existing materials, provided they are not incorporated into final deliverables.

8. CONFIDENTIALITY
Each party shall maintain in confidence all proprietary information disclosed by the other party and use it solely to perform this Agreement.

9. LIMITATION OF LIABILITY
In no event shall either party be liable for indirect, incidental, consequential, or punitive damages.

10. TERMINATION
Either party may terminate this Agreement with [days] written notice. Upon termination, Client shall pay for Services rendered through the termination date.

11. INDEPENDENT CONTRACTOR STATUS
Service Provider is an independent contractor and not an employee of Client. Service Provider is responsible for all payroll taxes and business expenses.

12. DISPUTE RESOLUTION
Disputes shall be resolved through [arbitration/mediation/litigation] in accordance with [governing law].

13. ENTIRE AGREEMENT
This Agreement constitutes the entire agreement and supersedes all prior understandings.

IN WITNESS WHEREOF:

SERVICE PROVIDER:
{provider}

By: ___________________________
Name: _________________________
Date: ___________________________

CLIENT:
{client}

By: ___________________________
Name: _________________________
Title: __________________________
Date: ___________________________
""".strip()


def _partnership_template(fields: dict) -> str:
    """Professional Partnership Agreement template."""
    partner1 = fields.get('partner1', '[Partner 1]')
    partner2 = fields.get('partner2', '[Partner 2]')
    business = fields.get('business_name', '[Business Name]')
    purpose = fields.get('business_purpose', '[Business Purpose]')
    equity = fields.get('equity_split', '50/50')
    capital = fields.get('capital_contribution', '[Capital Details]')
    
    return f"""
PARTNERSHIP AGREEMENT

THIS PARTNERSHIP AGREEMENT ("Agreement") is entered into on [Date], between {partner1} and {partner2} (collectively, "Partners").

RECITALS

WHEREAS, the Partners desire to form a partnership to engage in the business of {purpose}; and

WHEREAS, the Partners wish to establish their respective rights, duties, and obligations.

1. PARTNERSHIP NAME AND FORMATION
The Partners hereby form a general partnership under the name {business}, effective as of [Formation Date].

2. PRINCIPAL PLACE OF BUSINESS
The partnership principal place of business shall be located at [Address].

3. PARTNER CONTRIBUTIONS
Each Partner shall contribute capital to the partnership as follows:
{capital}

These contributions shall be made on or before [Date]. Partners may make additional contributions by mutual written consent.

4. OWNERSHIP AND PROFIT SHARING
   a) Ownership: The Partners shall own the partnership as follows: {equity}
   b) Profit Distribution: Net profits and losses shall be distributed in the same proportion as ownership.
   c) Drawing Accounts: Each Partner may draw up to $[amount] per [month/year] as an advance against profits.

5. MANAGEMENT AND DECISION MAKING
   a) Each Partner has the right to participate in the management and operation of the partnership.
   b) Routine operational decisions may be made by any Partner.
   c) Major decisions (amendments to this Agreement, sale of partnership assets, dissolution) require unanimous written consent.

6. DUTIES AND OBLIGATIONS
Each Partner shall:
   a) Devote necessary time and effort to partnership business;
   b) Maintain the confidentiality of partnership information;
   c) Keep accurate records of transactions;
   d) Act in the best interests of the partnership.

7. COMPENSATION FOR SERVICES
[If applicable: Each Partner shall receive a salary of $[amount] per [period], in addition to profit distributions.]

8. BOOKS AND RECORDS
Partnership books and records shall be maintained at the principal place of business. Each Partner has the right to inspect and copy records at reasonable times.

9. DISSOLUTION AND WINDING UP
Upon dissolution, partnership assets shall be liquidated and distributed as follows:
   a) Creditors (including creditors who are Partners)
   b) Partner capital contributions
   c) Net profit/loss in accordance with profit-sharing percentages

10. NON-COMPETITION
Upon dissolution or withdrawal, each Partner agrees not to compete with the partnership for [period] within [geographic area].

11. DISPUTE RESOLUTION
Disputes shall be resolved through [arbitration/mediation], in accordance with [governing law].

12. AMENDMENT
This Agreement may be amended only by written consent of all Partners.

13. ENTIRE AGREEMENT
This Agreement constitutes the entire agreement and supersedes all prior understandings.

IN WITNESS WHEREOF:

{partner1}

Signature: ___________________________
Date: ___________________________

{partner2}

Signature: ___________________________
Date: ___________________________
""".strip()


def _lease_template(fields: dict) -> str:
    """Professional Commercial Lease Agreement template."""
    landlord = fields.get('landlord', '[Landlord]')
    tenant = fields.get('tenant', '[Tenant]')
    address = fields.get('property_address', '[Property Address]')
    sqft = fields.get('square_footage', '[Square Footage]')
    rent = fields.get('monthly_rent', '[Monthly Rent]')
    term = fields.get('lease_term', '3')
    start = fields.get('start_date', '[Start Date]')
    
    return f"""
COMMERCIAL LEASE AGREEMENT

THIS COMMERCIAL LEASE AGREEMENT ("Lease") is entered into as of [Date], between {landlord} ("Landlord"), and {tenant} ("Tenant").

1. PROPERTY DESCRIPTION
Landlord hereby leases to Tenant, and Tenant hereby leases from Landlord, the real property and space commonly known as:

{address}

The leased premises contains approximately {sqft} square feet ("Premises").

2. LEASE TERM
   a) Commencement Date: {start}
   b) Lease Term: {term} (year(s)) from the Commencement Date ("Initial Term")
   c) Expiration: The Lease shall expire at 11:59 PM on [Expiration Date]

3. RENT AND ADDITIONAL CHARGES
   a) Base Rent: Tenant shall pay Landlord monthly rent of {rent} per month ("Base Rent"), payable on the [day] of each month.
   b) Operating Expenses: Tenant shall pay its proportionate share of property operating expenses (real estate taxes, insurance, maintenance, utilities).
   c) Late Charges: Late payments shall accrue interest at [rate]% per annum or the maximum legal rate, whichever is less.

4. SECURITY DEPOSIT
Tenant shall deposit with Landlord a security deposit of $[amount] ("Security Deposit"), to be held as security for Tenant's faithful performance.

5. PERMITTED USE
The Premises shall be used solely for [describe permitted use] and for no other purpose without Landlord's prior written consent.

6. MAINTENANCE AND REPAIRS
   a) Landlord shall maintain the roof, foundation, structural elements, and common areas.
   b) Tenant shall maintain the interior, including HVAC, lighting fixtures, and flooring.
   c) Tenant shall keep the Premises clean and in good condition.

7. INSURANCE AND INDEMNIFICATION
   a) Tenant shall maintain comprehensive general liability insurance with minimum coverage of $[amount].
   b) Tenant shall indemnify Landlord against claims arising from Tenant's use or occupancy of the Premises.

8. TENANT IMPROVEMENTS
   a) Landlord shall provide $[allowance] as a tenant improvement allowance (if applicable).
   b) Tenant shall be responsible for all construction costs beyond the allowance.

9. ASSIGNMENT AND SUBLETTING
Tenant shall not assign this Lease or sublet any portion of the Premises without Landlord's prior written consent, which shall not be unreasonably withheld.

10. LANDLORD'S RIGHT OF ENTRY
Landlord may enter the Premises for inspections, repairs, and emergency purposes upon reasonable notice (except in emergencies).

11. DEFAULT AND REMEDIES
If Tenant fails to pay rent or breaches any material term and fails to cure within [days] of written notice, Landlord may pursue eviction and recovery of rent plus damages.

12. UTILITIES AND SERVICES
   a) Tenant shall be responsible for electricity, gas, water, and waste removal.
   b) Tenant shall arrange and pay for telecommunications services.

13. COMPLIANCE WITH LAW
Tenant shall comply with all federal, state, and local laws, codes, and regulations.

14. RENEWAL OPTIONS
[If applicable: Tenant shall have the option to renew this Lease for [number] additional term(s) of [duration] each upon the same terms and conditions, provided Tenant provides written notice by [date].]

15. TERMINATION AND LEASE END
   a) Upon lease expiration, Tenant shall vacate the Premises in clean, undamaged condition.
   b) Landlord shall return the Security Deposit within [days] of vacation, less any deductions for damages or unpaid rent.

16. DISPUTE RESOLUTION
Disputes shall be resolved through [arbitration/litigation] in accordance with [governing law].

17. ENTIRE AGREEMENT
This Lease constitutes the entire agreement between the parties.

IN WITNESS WHEREOF:

LANDLORD:
{landlord}

By: ___________________________
Name: _________________________
Title: __________________________
Date: ___________________________

TENANT:
{tenant}

By: ___________________________
Name: _________________________
Title: __________________________
Date: ___________________________
""".strip()


def _purchase_template(fields: dict) -> str:
    """Professional Purchase Agreement template."""
    seller = fields.get('seller', '[Seller]')
    buyer = fields.get('buyer', '[Buyer]')
    item = fields.get('item_description', '[Item Description]')
    price = fields.get('purchase_price', '[Price]')
    closing = fields.get('closing_date', '[Closing Date]')
    payment_method = fields.get('payment_method', '[Payment Method]')
    condition = fields.get('condition', '[Condition]')
    
    return f"""
PURCHASE AGREEMENT

THIS PURCHASE AGREEMENT ("Agreement") is entered into as of [Date], between {seller} ("Seller"), and {buyer} ("Buyer").

1. PROPERTY AND PURCHASE PRICE
Seller agrees to sell, and Buyer agrees to purchase, the following property:

Description: {item}

Purchase Price: {price}

2. TERMS AND CONDITIONS
Seller shall deliver the property to Buyer in {condition} condition.

3. PAYMENT TERMS AND METHOD
Buyer shall pay the full purchase price of {price} via {payment_method}.

Payment shall be made as follows:
   a) Earnest Money Deposit: $[amount] to be held in escrow within [days] of this Agreement
   b) Balance: Balance due at closing

4. TITLE AND TRANSFER
   a) Seller warrants that they have good and marketable title to the property.
   b) Seller shall convey title free and clear of all liens and encumbrances (except as disclosed).
   c) Title transfer documents shall be executed at closing.

5. INSPECTION AND DUE DILIGENCE
   a) Buyer shall have [days] from the date hereof to inspect the property (if applicable).
   b) Buyer may conduct inspections for condition, title, and any other due diligence.
   c) If defects are discovered, Buyer may request repairs or price adjustment.

6. REPRESENTATIONS AND WARRANTIES
Seller represents and warrants that:
   a) Seller is the legal owner of the property;
   b) Property is free of liens, except as disclosed;
   c) Seller is not aware of any material defects or damage;
   d) All statements and disclosures are truthful and accurate.

7. CLOSING DATE AND LOCATION
   a) Closing shall occur on {closing} or such earlier date as mutually agreed.
   b) Closing shall take place at [Location] or such other location as agreed.
   c) Closing shall be conducted by [title company/attorney].

8. CLOSING DOCUMENTS
At closing, Seller shall deliver:
   a) Executed deed or bill of sale;
   b) Title insurance commitment;
   c) Disclosure documents;
   d) Keys and access devices (if applicable);
   e) All warranties and documentation.

9. PRORATIONS
The following shall be prorated as of the closing date:
   a) Property taxes
   b) Insurance
   c) Rent (if applicable)
   d) Utilities (if applicable)

10. POSSESSION
Buyer shall take possession of the property at closing.

11. RISK OF LOSS
Prior to closing, Seller bears all risk of loss or damage to the property. If material damage occurs, Buyer may terminate this Agreement or accept the property with an appropriate price reduction.

12. CONDITIONS TO CLOSING
Closing is conditioned upon:
   a) Title being clear and insurable;
   b) No material adverse change to the property;
   c) Representations and warranties being true at closing;
   d) Buyer obtaining financing (if applicable).

13. EARNEST MONEY
The earnest money deposit shall be applied toward the purchase price at closing or returned to Buyer if closing does not occur due to Seller's default.

14. DEFAULT AND REMEDIES
If Buyer defaults, Buyer forfeits the earnest money. If Seller defaults, Buyer may pursue specific performance or sue for damages.

15. DISCLOSURES
Seller shall provide all required property disclosures in accordance with applicable law.

16. ENTIRE AGREEMENT
This Agreement constitutes the entire agreement between the parties and supersedes all prior understandings.

17. GOVERNING LAW
This Agreement shall be governed by and construed in accordance with the laws of [State], without regard to conflict of law principles.

IN WITNESS WHEREOF:

SELLER:
{seller}

Signature: ___________________________
Print Name: _________________________
Date: ___________________________

BUYER:
{buyer}

Signature: ___________________________
Print Name: _________________________
Date: ___________________________
""".strip()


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
    fields = {'disclosing_party': '[Party 1]', 'receiving_party': '[Party 2]', 
              'effective_date': '[Date]', 'term_years': '2', 'disclosure_context': goal}
    return _nda_template(fields)


def generate_draft_from_fields(contract_type: str, fields: dict, goal: Optional[str] = None) -> str:
    """Generate a draft based on a contract type and structured fields."""
    context_lines = [f"{k.replace('_', ' ').title()}: {v}" for k, v in fields.items()]
    context = "\n".join(context_lines)
    if goal is None:
        goal = f"Create a {contract_type} contract using the supplied fields"

    # Try remote LLM first
    if _USE_REMOTE and _llm is not None and _prompt is not None:
        prompt_text = _prompt.format(context=context, goal=goal)
        try:
            out = _llm.invoke(prompt_text)
            return out.strip()
        except Exception:
            pass

    # Use appropriate template based on contract type
    if contract_type == 'nda':
        return _nda_template(fields)
    elif contract_type == 'employment':
        return _employment_template(fields)
    elif contract_type == 'service':
        return _service_template(fields)
    elif contract_type == 'partnership':
        return _partnership_template(fields)
    elif contract_type == 'lease':
        return _lease_template(fields)
    elif contract_type == 'purchase':
        return _purchase_template(fields)
    else:
        # Default to NDA if unknown type
        return _nda_template(fields)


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


if __name__ == "__main__":
    # Quick local test
    sample_fields = {
        'disclosing_party': 'Acme Corp',
        'receiving_party': 'Tech Innovations LLC',
        'effective_date': 'January 1, 2025',
        'term_years': '2'
    }
    print(generate_draft_from_fields('nda', sample_fields))
