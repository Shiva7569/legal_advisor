"""
Comprehensive Legal Agreement Generator with Protective Clauses
Generates: Employment, Lease, NDA, Partnership, Purchase, Service Agreements
"""

from datetime import datetime
from models.clause_library import format_clause, get_all_clauses

class AgreementGenerator:
    """Base class for all agreement types"""
    
    def __init__(self, protection_level='enterprise'):
        """
        Initialize generator
        
        Args:
            protection_level: 'standard', 'advanced', or 'enterprise'
        """
        self.protection_level = protection_level
        self.all_clauses = get_all_clauses()
        self.generated_at = datetime.now().strftime('%B %d, %Y')
    
    def _format_clause(self, clause_name, **replacements):
        """Format a protective clause with replacements"""
        return format_clause(clause_name, self.protection_level, **replacements)
    
    def _build_header(self, agreement_type, party1, party2):
        """Build agreement header"""
        return f"""
THIS {agreement_type.upper()} (hereinafter "Agreement") is entered into effective as of the date last signed below, by and between {party1} ("Party 1") and {party2} ("Party 2").

WHEREAS, Party 1 and Party 2 wish to enter into this Agreement on the terms and conditions set forth herein;

NOW, THEREFORE, in consideration of the mutual covenants and agreements contained herein, and for other good and valuable consideration, the receipt and sufficiency of which are hereby acknowledged, the parties agree as follows:
"""

    def _build_footer(self, party1_name, party2_name, include_witness=False):
        """Build agreement signature section"""
        footer = f"""
IN WITNESS WHEREOF, the parties have executed this Agreement as of the date first written above.

{party1_name}
By: ___________________________
Name: _________________________
Title: __________________________
Date: __________________________


{party2_name}
By: ___________________________
Name: _________________________
Title: __________________________
Date: __________________________
"""
        if include_witness:
            footer += """

WITNESSED BY:

Witness 1: ______________________
Name: __________________________
Date: __________________________

Witness 2: ______________________
Name: __________________________
Date: __________________________
"""
        return footer


class EmploymentAgreementGenerator(AgreementGenerator):
    """Generates employment agreements with full legal protections"""
    
    def generate(self, data):
        """Generate employment agreement from form data"""
        employer = data.get('employer_name', 'EMPLOYER')
        employee = data.get('employee_name', 'EMPLOYEE')
        position = data.get('position', 'Position')
        start_date = data.get('start_date', 'TBD')
        employment_type = data.get('employment_type', 'Full-Time')
        salary = data.get('salary', '[ANNUAL SALARY]')
        work_hours = data.get('work_hours', '40 hours per week')
        jurisdiction = data.get('jurisdiction', 'India')
        benefits = data.get('benefits', 'As per Company policy')
        additional_terms = data.get('additional_terms', 'None')

        employer_address = data.get('employer_address', '[REGISTERED ADDRESS]')
        employee_address = data.get('employee_address', '[RESIDENTIAL ADDRESS]')
        employer_representative = data.get('employer_representative', '[AUTHORIZED REPRESENTATIVE]')
        employee_parent_name = data.get('employee_parent_name', '[PARENT NAME]')
        employment_place = data.get('employment_place', jurisdiction)
        notice_period_days = data.get('notice_period_days', '30')
        probation_days = data.get('probation_days', '30')
        vacation_days = data.get('vacation_days', '24')

        agreement = f"""
EMPLOYMENT AGREEMENT

This Employment Agreement ("Agreement") is made on {start_date} at {employment_place}.

BY AND BETWEEN
{employer}, having its registered office at {employer_address}, represented by {employer_representative} (hereinafter referred to as the "Company" or "Employer", which expression shall, unless repugnant to the context, include its permitted successors and assigns),

AND
{employee}, child of {employee_parent_name}, residing at {employee_address} (hereinafter referred to as the "Employee", which expression shall, unless repugnant to the context, include permitted heirs and assigns).

WHEREAS, the parties desire to set out the terms and conditions governing the Employee's engagement with the Company.

NOW, THEREFORE, in consideration of the mutual promises and covenants contained herein, the parties agree as follows:

1. Employment
The Company appoints the Employee and the Employee accepts such appointment. The Employee shall faithfully, diligently, and to the best of the Employee's skill and ability perform all duties assigned by the Company. The Company may reasonably modify reporting lines, role scope, and assignments based on business needs.

2. Position and Responsibilities
The Employee shall serve as {position} on a {employment_type} basis.
Core responsibilities include:
- Executing role-specific functions assigned by management.
- Coordinating with internal teams to deliver business outcomes.
- Complying with all lawful instructions, policies, and codes of conduct.

3. Compensation and Reimbursements
a. The Employee shall be paid INR {salary} per annum, subject to applicable deductions and statutory withholdings.
b. Compensation may be reviewed periodically at the Company's discretion.
c. Authorized business expenses shall be reimbursed upon submission of valid supporting documents.

4. Work Hours and Leave
a. Regular working hours shall be {work_hours}, unless otherwise notified by the Company.
b. The Employee shall be entitled to {vacation_days} days of leave annually, or as per applicable policy and law.
c. Additional benefits: {benefits}.

5. Probation Period
The first {probation_days} days of employment shall be probation. During probation, the Company may terminate employment in accordance with applicable law and policy.

6. Performance and Conduct
a. The Employee's performance may be reviewed periodically.
b. The Employee shall comply with all Company policies, including anti-harassment, ethics, and information security policies.
c. The Employee shall not engage in theft, fraud, misrepresentation, or any unlawful act affecting the Company's business or reputation.

7. Exclusivity of Employment
During the term of employment, the Employee shall not undertake external employment, consulting, or business activity that creates conflict of interest, except with prior written consent of the Company.

8. Intellectual Property Assignment
All work product, inventions, developments, documentation, source code, designs, and other deliverables created by the Employee during employment that relate to the Company's business shall vest exclusively in the Company.
{self._format_clause('intellectual_property')}

9. Non-Compete and Non-Solicitation
During employment and for one (1) year after termination, the Employee shall not, without prior written consent of the Company:
a. Engage in directly competing business activity in a manner prohibited by law.
b. Solicit Company clients, employees, or contractors for competing purposes.

10. Confidentiality
The Employee acknowledges access to confidential and proprietary information and agrees to keep such information strictly confidential during and after employment.
{self._format_clause('confidentiality', jurisdiction=jurisdiction)}

11. Remedies
The Employee acknowledges that breach of obligations under Clauses 7 to 10 may cause irreparable harm to the Company. The Company shall be entitled to injunctive and other legal or equitable remedies in addition to any other rights available under law.

12. Termination
a. The Employee may terminate employment by giving at least {notice_period_days} days written notice.
b. The Company may terminate employment in accordance with contract, policy, and applicable law.
c. Upon termination, the Employee shall immediately return all Company property, records, credentials, and confidential material.
{self._format_clause('termination')}

13. Indemnity and Liability
{self._format_clause('indemnification')}
{self._format_clause('limitation_of_liability')}

14. Governing Law and Jurisdiction
This Agreement shall be governed by applicable laws of India and relevant local laws in {jurisdiction}. Disputes shall be resolved in accordance with applicable jurisdictional and procedural law.
{self._format_clause('governing_law', jurisdiction=jurisdiction)}

15. Entire Agreement and Severability
This Agreement constitutes the entire understanding between the parties and supersedes prior discussions or arrangements on this subject.
{self._format_clause('entire_agreement')}

If any provision of this Agreement is held invalid or unenforceable, the remaining provisions shall continue in full force and effect.

16. Additional Terms
{additional_terms}

IN WITNESS WHEREOF, the parties have executed this Agreement on the date first written above.

For and on behalf of {employer}
Authorized Signatory: ___________________________
Name: {employer_representative}
Date: ___________________________

Employee: {employee}
Signature: ___________________________
Date: ___________________________
"""

        return agreement


class NDAAgreementGenerator(AgreementGenerator):
    """Generates Non-Disclosure Agreements with strict protections"""
    
    def generate(self, data):
        """Generate NDA from form data"""
        
        disclosing_party = data.get('disclosing_party', 'DISCLOSING PARTY')
        receiving_party = data.get('receiving_party', 'RECEIVING PARTY')
        effective_date = data.get('effective_date', datetime.now().strftime('%B %d, %Y'))
        duration = data.get('duration', '3 years')
        jurisdiction = data.get('jurisdiction', '[STATE/JURISDICTION]')
        purpose = data.get('purpose', 'Evaluation of business opportunity')
        confidential_info = data.get('confidential_info', 'Trade secrets, financial information, business strategies')
        additional_terms = data.get('additional_terms', '')
        
        agreement = self._build_header('NON-DISCLOSURE AGREEMENT (NDA)', disclosing_party, receiving_party)
        
        agreement += f"""
1. PURPOSE
The parties wish to explore the possibility of a business relationship regarding {purpose}. In connection with this opportunity, Party 1 (Disclosing Party) will disclose to Party 2 (Receiving Party) certain confidential, proprietary, and sensitive information.

2. DEFINITION OF CONFIDENTIAL INFORMATION
As used in this Agreement, "Confidential Information" means all information disclosed by the Disclosing Party to the Receiving Party, including but not limited to:
    - Trade secrets and proprietary processes
    - Business plans and strategies
    - Financial information, including costs, pricing, and profit margins
    - Customer and supplier lists and contact information
    - Technical data, designs, and specifications
    - Unpublished research and development
    - Source code and documentation
    - Marketing strategies and plans
    - Any information marked as "Confidential" or that reasonably should be understood to be confidential

Specifically including: {confidential_info}

3. EXCLUSIONS FROM CONFIDENTIAL INFORMATION
Notwithstanding Section 2, Confidential Information does not include information that:
    a) Was known to the Receiving Party prior to disclosure, as evidenced by written records;
    b) Is rightfully received by the Receiving Party from a third party without breach of any confidentiality obligation;
    c) Is independently developed by the Receiving Party without use of or reference to Confidential Information;
    d) Is or becomes publicly available through no breach of this Agreement;
    e) Is required to be disclosed by law or court order, provided the Receiving Party gives prompt written notice to allow the Disclosing Party to seek protective measures.

{self._format_clause('confidentiality', jurisdiction=jurisdiction)}

5. PERMITTED USE
The Receiving Party shall use Confidential Information solely for the purpose stated herein and shall not use it for any other purpose without prior written consent. The Receiving Party shall limit access to Confidential Information to employees, consultants, and advisors who have a legitimate need to know and who are bound by confidentiality obligations.

6. STANDARD OF CARE
The Receiving Party shall protect Confidential Information using the same standard of care it uses to protect its own confidential information of similar nature, but no less than reasonable care.

{self._format_clause('indemnification')}

8. TERM AND DURATION
This Agreement shall become effective on {effective_date} and shall continue for a period of {duration}, unless earlier terminated by either party upon thirty (30) days' written notice. Confidentiality obligations regarding information in the Disclosing Party's possession shall survive termination of this Agreement.

{self._format_clause('limitation_of_liability')}

{self._format_clause('termination')}

11. NO OBLIGATION TO DISCLOSE
Nothing in this Agreement obligates the Disclosing Party to disclose any Confidential Information or to continue disclosing information.

12. NO GRANT OF RIGHTS
This Agreement grants no license or right to Confidential Information except as expressly provided herein. The Receiving Party acquires no rights by virtue of receiving Confidential Information.

{self._format_clause('entire_agreement')}

{self._format_clause('governing_law', jurisdiction=jurisdiction)}

{self._format_clause('force_majeure')}

{self._format_clause('notice_and_communication')}

16. EQUITABLE RELIEF
The parties acknowledge that breach of this Agreement will cause irreparable harm for which monetary damages are an insufficient remedy. Accordingly, the Disclosing Party shall be entitled to seek equitable relief, including injunction and specific performance, in addition to all other remedies available at law or in equity.

17. ADDITIONAL TERMS
{additional_terms}
"""
        agreement += self._build_footer(disclosing_party, receiving_party, include_witness=True)
        return agreement


class ServiceAgreementGenerator(AgreementGenerator):
    """Generates Service Agreements with comprehensive protections"""
    
    def generate(self, data):
        """Generate service agreement from form data"""
        
        provider = data.get('provider_name', 'SERVICE PROVIDER')
        client = data.get('client_name', 'CLIENT')
        start_date = data.get('start_date', 'TBD')
        end_date = data.get('end_date', 'TBD')
        payment_amount = data.get('payment_amount', '[AMOUNT]')
        payment_schedule = data.get('payment_schedule', 'Monthly')
        jurisdiction = data.get('jurisdiction', '[STATE/JURISDICTION]')
        service_description = data.get('service_description', 'As specified below')
        additional_terms = data.get('additional_terms', '')
        
        agreement = self._build_header('SERVICE AGREEMENT', provider, client)
        
        agreement += f"""
1. SERVICES
Party 1 agrees to provide the following services to Party 2 (the "Services"):
{service_description}

2. TERM
This Agreement shall commence on {start_date} and shall continue through {end_date}, unless earlier terminated in accordance with the provisions herein.

3. COMPENSATION AND PAYMENT TERMS
3.1 Fees: Party 2 shall pay Party 1 a total fee of {payment_amount} for the Services.

3.2 Payment Schedule: Payment shall be made {payment_schedule} as follows:
    - Invoice shall be submitted upon completion of milestones as specified below
    - Payment is due within thirty (30) days of invoice receipt
    - Late payments shall accrue interest at 1.5% per month or the maximum rate allowed by law

3.3 Expenses: [Specify if expenses are reimbursable and under what conditions]

{self._format_clause('payment_and_consideration')}

{self._format_clause('intellectual_property')}

6. PERFORMANCE STANDARDS
6.1 Quality: Party 1 shall perform the Services in a professional and workmanlike manner, consistent with industry standards.

6.2 [If enterprise protection level:]
{self._format_clause('performance_standards')} if self.protection_level == 'enterprise' else '6.2 Standards shall be measured through [specify measurement mechanisms]'

7. CONFIDENTIALITY
The parties shall maintain confidentiality regarding all non-public information disclosed during performance of this Agreement.

{self._format_clause('confidentiality', jurisdiction=jurisdiction)}

{self._format_clause('indemnification')}

{self._format_clause('limitation_of_liability')}

{self._format_clause('termination')}

{self._format_clause('warranties_and_disclaimers')}

{self._format_clause('entire_agreement')}

{self._format_clause('governing_law', jurisdiction=jurisdiction)}

{self._format_clause('force_majeure')}

{self._format_clause('notice_and_communication')}

15. INDEPENDENT CONTRACTOR STATUS
[If applicable] Party 1 is an independent contractor and not an employee of Party 2. Party 1 is solely responsible for all taxes, insurance, and withholdings related to compensation received hereunder.

16. ADDITIONAL TERMS
{additional_terms}
"""
        agreement += self._build_footer(provider, client, include_witness=True)
        return agreement


class LeaseAgreementGenerator(AgreementGenerator):
    """Generates Lease Agreements with protective clauses for both parties"""
    
    def generate(self, data):
        """Generate lease agreement from form data"""
        
        landlord = data.get('landlord_name', 'LANDLORD')
        tenant = data.get('tenant_name', 'TENANT')
        property_address = data.get('property_address', '[PROPERTY ADDRESS]')
        start_date = data.get('start_date', 'TBD')
        end_date = data.get('end_date', 'TBD')
        monthly_rent = data.get('monthly_rent', '[MONTHLY RENT]')
        security_deposit = data.get('security_deposit', '[DEPOSIT AMOUNT]')
        lease_type = data.get('lease_type', 'Residential')
        jurisdiction = data.get('jurisdiction', '[STATE/JURISDICTION]')
        additional_terms = data.get('additional_terms', '')
        
        agreement = self._build_header('LEASE AGREEMENT', landlord, tenant)
        
        agreement += f"""
1. PREMISES
The Landlord leases to the Tenant and the Tenant leases from the Landlord the following property located at:
{property_address}

And all fixtures, appliances, and improvements attached thereto (the "Premises").

2. TERM OF LEASE
2.1 Commencement: The lease term shall commence on {start_date}.

2.2 Expiration: The lease term shall expire at 11:59 PM on {end_date}, unless sooner terminated in accordance with this Agreement.

2.3 Renewal: [Specify renewal terms or note that lease does not automatically renew]

3. RENT AND UTILITIES
3.1 Monthly Rent: The Tenant shall pay monthly rent in the amount of {monthly_rent}, payable on the first day of each month.

3.2 Payment Method: Rent shall be paid to: [PAYMENT ADDRESS/METHOD]

3.3 Late Payment: Rent not received by the [X] day of the month shall be considered late. A late fee of [X%] or $[X], whichever is greater, shall be assessed for late payments.

3.4 Utilities: The Tenant shall pay for all utilities unless otherwise specified herein: [SPECIFY which party pays for utilities]

4. SECURITY DEPOSIT
4.1 Amount: Tenant shall provide a security deposit in the amount of {security_deposit}.

4.2 Purpose: The security deposit shall secure the Tenant's faithful performance of this Agreement and shall be returned within [NUMBER] days after lease termination, less any lawful deductions.

4.3 Non-Interest Bearing: The security deposit shall not bear interest unless required by state law.

4.4 Deductions: The Landlord may deduct from the security deposit for unpaid rent, damages beyond normal wear and tear, and any amounts owed under this Agreement.

{self._format_clause('confidentiality', jurisdiction=jurisdiction)}

6. MAINTENANCE AND REPAIRS
6.1 Landlord Responsibilities: The Landlord shall maintain the Premises in compliance with all applicable building, housing, and health codes.

6.2 Tenant Responsibilities: The Tenant shall maintain the Premises in good, clean, and sanitary condition and shall be responsible for damage caused by Tenant negligence or misuse.

6.3 Pest Control: [Specify responsibility for pest control]

6.4 Repairs: The Tenant shall notify the Landlord promptly of any needed repairs. Emergency repairs shall be made by the Landlord within [X] days.

7. USE OF PREMISES
7.1 Permitted Use: The Premises shall be used solely for {lease_type} purposes.

7.2 Prohibited Uses: The Tenant shall not use the Premises for:
    - Illegal activities
    - Business purposes [unless authorized in writing]
    - Nuisance causes or disturbances
    - Keeping of animals [unless specified: {data.get('pets_allowed', 'No pets allowed')}]
    - Subletting without written consent

7.3 Occupancy: The Premises may be occupied by: [SPECIFY number of occupants/authorized residents]

{self._format_clause('indemnification')}

{self._format_clause('limitation_of_liability')}

9. TERMINATION AND REMOVAL
9.1 Notice to Vacate: Either party desiring to terminate this lease shall provide [60] days' written notice.

9.2 Early Termination: Tenant paying early termination fee of [X months' rent] may terminate early. Improper termination shall result in loss of deposits and legal action.

9.3 Move-Out: On the lease termination date, Tenant shall:
    - Return all keys
    - Remove all personal property
    - Leave the Premises clean and in good repair, except for normal wear and tear
    - Provide forwarding address for any deposits

{self._format_clause('termination')}

{self._format_clause('entire_agreement')}

{self._format_clause('governing_law', jurisdiction=jurisdiction)}

{self._format_clause('notice_and_communication')}

12. ADDITIONAL TERMS
{additional_terms}
"""
        agreement += self._build_footer(landlord, tenant, include_witness=False)
        return agreement


class PartnershipAgreementGenerator(AgreementGenerator):
    """Generates Partnership Agreements with full legal structure"""
    
    def generate(self, data):
        """Generate partnership agreement from form data"""
        
        partner1 = data.get('partner1_name', 'PARTNER 1')
        partner2 = data.get('partner2_name', 'PARTNER 2')
        business_name = data.get('business_name', '[BUSINESS NAME]')
        business_purpose = data.get('business_purpose', 'General business purposes')
        capital_contribution1 = data.get('capital_contribution1', '[AMOUNT]')
        capital_contribution2 = data.get('capital_contribution2', '[AMOUNT]')
        profit_sharing1 = data.get('profit_sharing1', '[X]%')
        profit_sharing2 = data.get('profit_sharing2', '[X]%')
        jurisdiction = data.get('jurisdiction', '[STATE/JURISDICTION]')
        additional_terms = data.get('additional_terms', '')
        
        agreement = self._build_header('PARTNERSHIP AGREEMENT', partner1, partner2)
        
        agreement += f"""
1. FORMATION AND NAME
1.1 Formation: The parties hereby form a general partnership under the laws of {jurisdiction}.

1.2 Business Name: The partnership shall be named: {business_name}

1.3 Purpose: The partnership shall engage in: {business_purpose}

2. CAPITAL CONTRIBUTIONS
2.1 Partner 1 Contribution: Partner 1 shall contribute {capital_contribution1}

2.2 Partner 2 Contribution: Partner 2 shall contribute {capital_contribution2}

2.3 Additional Capital: Partners may agree in writing to contribute additional capital to the partnership.

3. PROFIT AND LOSS DISTRIBUTION
3.1 Net Profits: Partnership net profits shall be distributed as follows:
    - Partner 1: {profit_sharing1}
    - Partner 2: {profit_sharing2}

3.2 Net Losses: Losses shall be borne in the same proportions as profits.

3.3 Distributions: Distributions shall be made [quarterly/annually] as determined by partnership agreement.

4. MANAGEMENT AND DECISION-MAKING
4.1 Management Authority: All partners shall have equal authority in the management and operation of the partnership unless otherwise specified.

4.2 Voting: Decisions shall be made by majority vote of partners. Major decisions require unanimous consent:
    - Admission of new partners
    - Sale or disposition of partnership assets
    - Dissolution of partnership
    - Changes to partnership agreement
    - Borrowing in excess of $[X]

4.3 Meetings: Partnership meetings shall be held [quarterly/as needed] with all partners provided written notice.

{self._format_clause('confidentiality', jurisdiction=jurisdiction)}

{self._format_clause('intellectual_property')}

6. TRANSFER OF PARTNERSHIP INTERESTS
6.1 Restrictions: No partner may transfer, sell, assign, or pledge their partnership interest without written consent of all other partners.

6.2 Right of First Refusal: If a partner wishes to transfer their interest, other partners have the right to purchase the interest under the same terms offered to third parties.

6.3 Death or Disability: Upon death or disability of a partner, the remaining partners shall have ninety (90) days to purchase the deceased/disabled partner's interest at fair market value.

{self._format_clause('indemnification')}

{self._format_clause('limitation_of_liability')}

8. DISPUTE RESOLUTION
Disputes between partners shall first be addressed through good faith negotiation, followed by mediation, and if necessary, binding arbitration under the rules applicable in {jurisdiction}.

{self._format_clause('termination')}

{self._format_clause('entire_agreement')}

{self._format_clause('governing_law', jurisdiction=jurisdiction)}

{self._format_clause('force_majeure')}

{self._format_clause('notice_and_communication')}

12. ADDITIONAL TERMS
{additional_terms}
"""
        agreement += self._build_footer(partner1, partner2, include_witness=True)
        return agreement


class PurchaseAgreementGenerator(AgreementGenerator):
    """Generates Purchase Agreements with protective terms"""
    
    def generate(self, data):
        """Generate purchase agreement from form data"""
        
        buyer = data.get('buyer_name', 'BUYER')
        seller = data.get('seller_name', 'SELLER')
        item_description = data.get('item_description', '[ITEM DESCRIPTION]')
        purchase_price = data.get('purchase_price', '[PURCHASE PRICE]')
        payment_method = data.get('payment_method', 'Wire transfer upon signing')
        delivery_date = data.get('delivery_date', 'TBD')
        jurisdiction = data.get('jurisdiction', '[STATE/JURISDICTION]')
        additional_terms = data.get('additional_terms', '')
        
        agreement = self._build_header('PURCHASE AGREEMENT', buyer, seller)
        
        agreement += f"""
1. ITEM FOR SALE
The Seller agrees to sell to the Buyer and the Buyer agrees to purchase from the Seller, the following item(s):

{item_description}

2. PURCHASE PRICE AND PAYMENT TERMS
2.1 Total Purchase Price: The total purchase price shall be {purchase_price}.

2.2 Payment Method: Payment shall be made via {payment_method}

2.3 Payment Schedule: [Specify if payment is in installments or due upon signing]

2.4 Taxes: [Specify responsibility for sales tax, transfer taxes, etc.]

3. DELIVERY AND TRANSFER OF TITLE
3.1 Delivery Date: The item(s) shall be delivered to the Buyer on or before {delivery_date}.

3.2 Delivery Location: Delivery location shall be: [DELIVERY ADDRESS]

3.3 Condition: The item(s) shall be delivered in [CONDITION] condition.

3.4 Transfer of Title: Title to the item(s) shall transfer to the Buyer upon:
    ☐ Delivery and receipt of payment
    ☐ Execution of this Agreement
    ☐ [Other: specify conditions]

{self._format_clause('warranties_and_disclaimers')}

5. INSPECTION AND ACCEPTANCE
5.1 Inspection Period: The Buyer shall have [X] days from delivery to inspect the item(s).

5.2 Acceptance: Failure to reject the item(s) within the inspection period shall constitute acceptance.

5.3 Rejection: If the item(s) do not conform to the warranty, the Buyer may reject within [X] days and shall be entitled to:
    ☐ Full refund
    ☐ Repair or replacement
    ☐ [Other resolution]

{self._format_clause('indemnification')}

{self._format_clause('limitation_of_liability')}

7. RISK OF LOSS
Prior to delivery, risk of loss shall be borne by the Seller. Upon delivery, risk of loss transfers to the Buyer.

{self._format_clause('termination')}

{self._format_clause('entire_agreement')}

{self._format_clause('governing_law', jurisdiction=jurisdiction)}

{self._format_clause('force_majeure')}

{self._format_clause('notice_and_communication')}

11. ADDITIONAL TERMS
{additional_terms}
"""
        agreement += self._build_footer(buyer, seller, include_witness=False)
        return agreement


# Factory function to get the appropriate generator
def get_agreement_generator(agreement_type, protection_level='enterprise'):
    """
    Get the appropriate agreement generator
    
    Args:
        agreement_type: Type of agreement to generate
        protection_level: Level of legal protection ('standard', 'advanced', 'enterprise')
    
    Returns:
        Agreement generator instance
    """
    generators = {
        'employment': EmploymentAgreementGenerator,
        'nda': NDAAgreementGenerator,
        'service': ServiceAgreementGenerator,
        'lease': LeaseAgreementGenerator,
        'partnership': PartnershipAgreementGenerator,
        'purchase': PurchaseAgreementGenerator,
    }
    
    generator_class = generators.get(agreement_type.lower())
    if not generator_class:
        raise ValueError(f"Unknown agreement type: {agreement_type}")
    
    return generator_class(protection_level)
