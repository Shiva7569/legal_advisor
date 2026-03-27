"""
Test script to demonstrate accurate NDA/Contract extraction with complex questions
Shows how the enhanced system extracts exact information from uploaded documents
"""

from models.query_model import (
    extract_parties_from_document,
    extract_dates_from_document,
    extract_term_duration,
    extract_obligations_from_document,
    extract_risks_from_document,
    extract_conditions_from_document,
    extract_termination_from_document,
    extract_specific_info,
    is_contract_related_question
)

# Sample NDA text
nda_text = """
NON-DISCLOSURE AGREEMENT (NDA)
This Non-Disclosure Agreement ("Agreement") is made and entered into as of July 31, 2025, by
and between:
Disclosing Party: Ayesha Innovations Pvt. Ltd.
Receiving Party: John Doe (Independent Contractor)

1. Purpose
The Receiving Party agrees to receive confidential information solely for the purpose of evaluating
potential collaboration with the Disclosing Party.

2. Definition of Confidential Information
"Confidential Information" includes all written, electronic, or oral information disclosed that is
designated as confidential or reasonably should be understood to be confidential.

3. Obligations of Receiving Party
The Receiving Party agrees to:
a) Maintain the confidentiality of the information
b) Not disclose it to third parties without written consent
c) Use it only for the stated purpose
d) Protect the information with reasonable security measures
e) Return or destroy all confidential information upon termination

4. Limitation of Liability
In no event shall either party be liable for any indirect, incidental, or consequential damages.
Neither party shall be liable for breach of this Agreement unless the breach is material and substantial.

5. Term
This Agreement will remain in effect for two (2) years from the date of disclosure.

6. Termination
This Agreement may be terminated by either party with thirty (30) days written notice.
Upon termination, all confidential information must be returned or destroyed within fourteen (14) days.

7. Governing Law
This Agreement shall be governed by and construed in accordance with applicable law.
"""

def test_party_extraction():
    """Test party extraction from NDA"""
    print("=" * 60)
    print("TEST 1: Extract Parties from Contract")
    print("=" * 60)
    parties = extract_parties_from_document(nda_text)
    print("Question: What are the parties included in the agreement?")
    print("\nExtracted Parties:")
    for party in parties:
        print(f"  - {party}")
    print()

def test_date_extraction():
    """Test date extraction from NDA"""
    print("=" * 60)
    print("TEST 2: Extract Dates from Contract")
    print("=" * 60)
    dates = extract_dates_from_document(nda_text)
    print("Question: What are the dates mentioned in the agreement?")
    print("\nExtracted Dates:")
    for date in dates:
        print(f"  - {date}")
    print()

def test_term_extraction():
    """Test term/duration extraction from NDA"""
    print("=" * 60)
    print("TEST 3: Extract Agreement Term/Duration")
    print("=" * 60)
    terms = extract_term_duration(nda_text)
    print("Question: What is the term/duration of the agreement?")
    print("\nExtracted Terms:")
    for term in terms:
        print(f"  - {term.strip()}")
    print()

def test_obligations_extraction():
    """Test obligations extraction"""
    print("=" * 60)
    print("TEST 4: Extract Obligations")
    print("=" * 60)
    obligations = extract_obligations_from_document(nda_text)
    print("Question: What are the obligations present in the contract?")
    print("\nExtracted Obligations:")
    for obl in obligations:
        print(f"  - {obl.strip()}")
    print()

def test_risks_extraction():
    """Test risks and liabilities extraction"""
    print("=" * 60)
    print("TEST 5: Extract Risks and Liabilities")
    print("=" * 60)
    risks = extract_risks_from_document(nda_text)
    print("Question: Are there any risks or liabilities in the contract?")
    print("\nExtracted Risks:")
    for risk in risks:
        print(f"  - {risk.strip()}")
    print()

def test_conditions_extraction():
    """Test conditions extraction"""
    print("=" * 60)
    print("TEST 6: Extract Conditions and Provisions")
    print("=" * 60)
    conditions = extract_conditions_from_document(nda_text)
    print("Question: What are the conditions and provisions in the contract?")
    print("\nExtracted Conditions:")
    for cond in conditions:
        print(f"  - {cond.strip()}")
    print()

def test_termination_extraction():
    """Test termination clause extraction"""
    print("=" * 60)
    print("TEST 7: Extract Termination Clauses")
    print("=" * 60)
    termination = extract_termination_from_document(nda_text)
    print("Question: What are the termination clauses?")
    print("\nExtracted Termination Clauses:")
    for term in termination:
        print(f"  - {term.strip()}")
    print()

def test_contract_related_questions():
    """Test contract-related question detection"""
    print("=" * 60)
    print("TEST 8: Contract-Related Question Detection")
    print("=" * 60)
    
    test_questions = [
        "What are the parties?",
        "Are there any risks?",
        "What are the obligations?",
        "How long is the contract?",
        "What is 2+2?",
        "Tell me a joke",
        "What is the weather today?",
    ]
    
    for q in test_questions:
        is_related = is_contract_related_question(q)
        print(f"Question: '{q}'")
        print(f"Contract-related: {is_related}")
        print()

def test_complex_queries():
    """Test complex query responses"""
    print("=" * 60)
    print("TEST 9: Complex Query Processing")
    print("=" * 60)
    
    questions = [
        "What are the parties involved in this agreement?",
        "Are there any risks in this contract?",
        "What are the obligations of the receiving party?",
        "What is the duration of this agreement?",
        "What are the conditions in this contract?",
        "How can this agreement be terminated?",
    ]
    
    for question in questions:
        print(f"\nQuestion: {question}")
        response = extract_specific_info("", question, nda_text)
        print(f"Answer:\n{response}")
        print("-" * 40)

if __name__ == "__main__":
    print("\n")
    print("╔" + "=" * 58 + "╗")
    print("║" + " " * 8 + "ENHANCED NDA EXTRACTION TEST SUITE" + " " * 16 + "║")
    print("╚" + "=" * 58 + "╝")
    print("\n")
    
    test_party_extraction()
    test_date_extraction()
    test_term_extraction()
    test_obligations_extraction()
    test_risks_extraction()
    test_conditions_extraction()
    test_termination_extraction()
    test_contract_related_questions()
    test_complex_queries()
    
    print("\n" + "=" * 60)
    print("All tests completed!")
    print("=" * 60)
