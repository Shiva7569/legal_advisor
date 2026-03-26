"""
Comprehensive Legal Protective Clause Library
Contains all standard, advanced, and enterprise-level protective clauses
"""

STANDARD_CLAUSES = {
    'confidentiality': """
CONFIDENTIALITY AND NON-DISCLOSURE
1. Definition: "Confidential Information" means all non-public information disclosed by either party, including but not limited to trade secrets, business strategies, financial information, customer lists, and proprietary processes.

2. Obligations: The receiving party agrees to maintain the confidentiality of all Confidential Information and shall not disclose it to third parties without prior written consent from the disclosing party.

3. Duration: Confidentiality obligations shall survive termination of this Agreement for a period of three (3) years.
""",

    'limitation_of_liability': """
LIMITATION OF LIABILITY
1. EXCEPT AS PROVIDED HEREIN, IN NO EVENT SHALL EITHER PARTY BE LIABLE FOR ANY INDIRECT, INCIDENTAL, SPECIAL, CONSEQUENTIAL, OR PUNITIVE DAMAGES, INCLUDING BUT NOT LIMITED TO LOSS OF PROFITS, REVENUE, DATA, OR USE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGES.

2. EACH PARTY'S TOTAL LIABILITY UNDER THIS AGREEMENT SHALL NOT EXCEED THE TOTAL AMOUNT PAID OR PAYABLE BY THE OTHER PARTY IN THE TWELVE (12) MONTHS PRECEDING THE EVENT GIVING RISE TO LIABILITY.
""",

    'indemnification': """
INDEMNIFICATION
1. Each party (the "Indemnifying Party") shall indemnify, defend, and hold harmless the other party (the "Indemnified Party") from and against any and all claims, damages, liabilities, costs, and expenses (including reasonable attorneys' fees) arising out of or related to:
   a) Any breach of this Agreement by the Indemnifying Party;
   b) The Indemnifying Party's violation of any applicable laws or regulations;
   c) Any third-party claims alleging infringement of intellectual property rights.

2. The Indemnified Party shall promptly notify the Indemnifying Party of any claim and provide reasonable cooperation in the defense thereof.
""",

    'termination': """
TERMINATION
1. For Cause: Either party may terminate this Agreement immediately upon written notice if the other party materially breaches this Agreement and fails to cure such breach within thirty (30) days of receiving written notice.

2. For Convenience: Either party may terminate this Agreement without cause upon ninety (90) days' written notice to the other party.

3. Effect of Termination: Upon termination, all obligations and rights under this Agreement shall cease, except for those provisions that by their nature are intended to survive termination.
""",

    'governing_law': """
GOVERNING LAW AND DISPUTE RESOLUTION
1. This Agreement shall be governed by and construed in accordance with the laws of [JURISDICTION], without regard to its conflict of law provisions.

2. Dispute Resolution: 
   a) Any dispute arising under this Agreement shall first be subject to good faith negotiation between the parties for thirty (30) days.
   b) If negotiation fails, the dispute shall be resolved through binding arbitration in [JURISDICTION] under the rules of the American Arbitration Association.
   c) Each party shall bear its own costs and attorneys' fees.
""",

    'force_majeure': """
FORCE MAJEURE
1. Neither party shall be liable for failure to perform its obligations under this Agreement caused by circumstances beyond its reasonable control, including but not limited to: acts of God, natural disasters, war, terrorism, pandemics, government actions, or utility failures.

2. The affected party shall provide prompt written notice of the force majeure event and shall take reasonable steps to mitigate the impact and resume performance.

3. If force majeure prevents performance for more than sixty (60) days, either party may terminate this Agreement.
""",
}

ADVANCED_CLAUSES = {
    'warranties_and_disclaimers': """
WARRANTIES AND DISCLAIMERS
1. Mutual Warranties: Each party represents and warrants that:
   a) It has full authority to enter into and perform this Agreement;
   b) No conflicting agreements exist that would prevent performance;
   c) All information provided is accurate and complete.

2. DISCLAIMER OF WARRANTIES: EXCEPT AS EXPRESSLY PROVIDED IN THIS AGREEMENT, EACH PARTY DISCLAIMS ALL OTHER WARRANTIES, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE, AND NONINFRINGEMENT.

3. Warranty Period: Warranties regarding services/products shall remain in effect for thirty (30) days from delivery/performance.
""",

    'intellectual_property': """
INTELLECTUAL PROPERTY RIGHTS
1. Ownership: Each party retains all right, title, and interest in its pre-existing intellectual property and any modifications or derivatives thereof.

2. License Grant: Each party grants the other party a limited, non-exclusive, non-transferable license to use intellectual property solely for performance under this Agreement.

3. Infringement: The providing party warrants that any intellectual property provided does not infringe upon third-party rights. If infringement occurs, the providing party shall either obtain rights, modify the work, or terminate the affected part.

4. Confidentiality of IP: All intellectual property information is confidential and subject to appropriate protections.
""",

    'payment_and_consideration': """
PAYMENT TERMS AND CONDITIONS
1. Payment Obligation: The Client shall pay the Service Provider the fees specified herein according to the following terms:
   a) Invoices shall be issued upon [completion of work/monthly/as specified];
   b) Payment is due within thirty (30) days of invoice date;
   c) Late payments shall accrue interest at 1.5% per month or the maximum rate allowed by law.

2. Taxes: The Client is responsible for all applicable taxes, except for taxes based on the Service Provider's income.

3. Non-Refundable: All fees are non-refundable except where required by law, unless otherwise expressly stated.
""",

    'severability': """
SEVERABILITY AND WAIVER
1. If any provision of this Agreement is held to be invalid or unenforceable, such provision shall be modified to the minimum extent necessary to make it enforceable, and the remaining provisions shall remain in full force and effect.

2. No failure or delay by either party in exercising any right shall operate as a waiver thereof, nor shall any single or partial exercise preclude any other or further exercise or the exercise of any other right.
""",

    'entire_agreement': """
ENTIRE AGREEMENT
This Agreement, together with all exhibits and schedules, constitutes the entire agreement between the parties and supersedes all prior negotiations, understandings, and agreements, whether written or oral. No modifications or amendments shall be valid unless in writing and signed by both parties.
""",

    'notice_and_communication': """
NOTICE AND COMMUNICATION
1. Any notice required under this Agreement shall be in writing and delivered by:
   a) Personal delivery;
   b) Overnight courier service;
   c) Certified mail, return receipt requested;
   d) Email with read receipt confirmation.

2. Notices shall be sent to the addresses specified by each party, and shall be effective upon receipt.

3. A party may update its contact information by providing written notice to the other party.
""",
}

ENTERPRISE_CLAUSES = {
    'audit_and_compliance': """
AUDIT AND COMPLIANCE RIGHTS
1. Audit Rights: The Client may audit the Service Provider's records and facilities at reasonable times and with ten (10) business days' notice to verify compliance with this Agreement and applicable laws.

2. Compliance Certification: The Service Provider shall provide annual certification of compliance with applicable data protection, security, and regulatory standards.

3. Remediation: If an audit reveals non-compliance, the Service Provider shall promptly remediate at its own expense.
""",

    'data_protection': """
DATA PROTECTION AND PRIVACY
1. Data Processing: The parties shall process personal data in accordance with all applicable data protection laws, including GDPR and CCPA.

2. Data Security: The Service Provider shall implement reasonable and appropriate security measures to protect all data, including encryption, access controls, and regular security assessments.

3. Data Breach Notification: In case of any actual or suspected data breach, the Service Provider shall notify the Client within twenty-four (24) hours and take all necessary remedial actions.

4. Data Retention: All data shall be retained only as long as necessary for the performance of this Agreement and deleted securely upon termination.
""",

    'liability_insurance': """
INSURANCE REQUIREMENTS
1. Professional Liability: The Service Provider shall maintain professional liability insurance with minimum coverage of [AMOUNT] per occurrence and [AMOUNT] aggregate.

2. General Liability: The Service Provider shall maintain general liability insurance with minimum coverage of [AMOUNT] per occurrence and [AMOUNT] aggregate.

3. Evidence of Coverage: The Service Provider shall provide proof of insurance to the Client upon request and shall ensure renewal of policies.

4. Notification: The Service Provider shall notify the Client immediately upon cancellation or material modification of any insurance policy.
""",

    'performance_standards': """
PERFORMANCE STANDARDS AND SERVICE LEVELS
1. Service Availability: The Service Provider shall maintain at least [99%] uptime availability, measured monthly, excluding scheduled maintenance windows.

2. Response Time: For critical issues, the Service Provider shall respond within [4] hours; for major issues within [8] hours; for minor issues within [24] hours.

3. Support: The Service Provider shall provide support [24/7/business hours], via [phone/email/chat] as specified.

4. Performance Monitoring: The Service Provider shall provide monthly reports detailing performance against agreed service levels.

5. Service Credits: If service levels are not met, the Client shall be entitled to service credits as follows: [specify credit structure].
""",

    'continuity_and_backup': """
BUSINESS CONTINUITY AND DISASTER RECOVERY
1. Backup: The Service Provider shall maintain secure, regularly verified backups of all Client data, with recovery time objective (RTO) of [X] hours and recovery point objective (RPO) of [X] hours.

2. Disaster Recovery Plan: The Service Provider shall maintain and test a documented disaster recovery plan at least [semi-annually/annually].

3. Alternative Processing Sites: The Service Provider shall maintain alternative processing sites capable of resuming services within the RTO specified herein.

4. Notification: The Service Provider shall notify the Client immediately of any disaster or event triggering the disaster recovery plan.
""",

    'audit_trail_and_logging': """
AUDIT TRAIL AND LOGGING
1. System Logging: All access to systems and data shall be logged with user identification, timestamp, and nature of action.

2. Log Retention: System logs shall be retained for a minimum of [one (1) year] and made available to Client upon request.

3. Audit Trail Security: All logs shall be protected against modification or deletion and shall be made available for Client review.

4. Anomaly Detection: The Service Provider shall implement systems to detect and log suspicious or unauthorized access attempts.
""",

    'change_management': """
CHANGE MANAGEMENT AND VERSIONING
1. Change Control: No material changes to products or services shall be made without prior written consent from the Client.

2. Version Control: The Service Provider shall maintain version control and provide the Client with advance notice of updates, including testing and rollback procedures.

3. Scheduled Maintenance: Scheduled maintenance shall occur during agreed maintenance windows and shall not exceed [8] hours per month.

4. Emergency Changes: For security patches or critical bug fixes, the Service Provider may implement emergency changes with notification to the Client.
""",

    'subcontracting_restrictions': """
SUBCONTRACTING AND THIRD PARTIES
1. No Subcontracting: The Service Provider shall not subcontract any portion of this Agreement without prior written consent from the Client.

2. Approved Subcontractors: Any approved subcontractors shall be subject to the same confidentiality and security obligations as the Service Provider.

3. Liability: The Service Provider remains fully liable for all actions and omissions of any subcontractors and shall flow down all applicable contractual obligations.

4. Third-Party Services: The Service Provider shall provide the Client with a list of any third-party services integrated into the deliverables.
""",

    'transition_assistance': """
TRANSITION ASSISTANCE
1. Cooperation: Upon termination or expiration of this Agreement, the Service Provider shall provide reasonable cooperation and assistance for transition to alternative service providers.

2. Data Migration: The Service Provider shall provide data in open, standard formats and shall assist in migrating data to systems of the Client's choosing.

3. Knowledge Transfer: The Service Provider shall provide reasonable documentation, training, and knowledge transfer to enable the Client to assume operations.

4. Transition Services: The Service Provider may offer transition services on a time-and-materials basis, with pricing provided in advance.
""",

    'offboarding_security': """
OFFBOARDING AND SECURITY UPON TERMINATION
1. Access Termination: Upon termination, the Service Provider shall immediately terminate all Client and employee access to Client data and systems.

2. Data Return: The Service Provider shall securely return or destroy all Client data, at the Client's election, within [thirty (30)] days.

3. No Retention: The Service Provider shall not retain any copies of Client data except as required by law, and shall certify destruction in writing.

4. Vendor Access: All third-party or vendor access shall be terminated immediately upon notification of termination.
""",
}

def get_all_clauses():
    """Return all available clauses organized by protection level"""
    return {
        'standard': STANDARD_CLAUSES,
        'advanced': ADVANCED_CLAUSES,
        'enterprise': ENTERPRISE_CLAUSES,
    }

def get_clause_by_category(category):
    """Get clauses by protection level"""
    all_clauses = get_all_clauses()
    return all_clauses.get(category, {})

def format_clause(clause_name, protection_level='standard', **replacements):
    """
    Format a clause with variable replacements
    
    Args:
        clause_name: Name of the clause
        protection_level: 'standard', 'advanced', or 'enterprise'
        **replacements: Key-value pairs for placeholder replacement
    
    Returns:
        Formatted clause text
    """
    all_clauses = get_all_clauses()
    clauses = all_clauses.get(protection_level, {})
    clause_text = clauses.get(clause_name, '')
    
    # Replace placeholders
    for key, value in replacements.items():
        clause_text = clause_text.replace(f'[{key.upper()}]', str(value))
    
    return clause_text
