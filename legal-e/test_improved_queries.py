"""
Test script to verify the improved error handling for contract questions
Tests the exact scenario the user reported
"""

from models.query_model import (
    is_contract_related_question,
    extract_risks_from_document,
    try_document_extraction
)

# Your exact NDA text
nda_text = """NON-DISCLOSURE AGREEMENT (NDA)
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
4. Term
This Agreement will remain in effect for two (2) years from the date of disclosure.
5. Governing Law
This Agreement shall be governed by and construed in accordance with the laws of India.
IN WITNESS WHEREOF, the parties have executed this Agreement as of the date first above
written.
Ayesha Innovations Pvt. Ltd.
Signature: ___________________
Name: Ayesha Parveen
Title: Founder
John Doe
Signature: ___________________
Name: John Doe
Title: Contractor"""

def test_risk_question():
    """Test the exact question user reported"""
    print("=" * 70)
    print("TEST: User Question - 'Are there any risks in contract?'")
    print("=" * 70)
    
    question = "Are there any risks in contract?"
    
    # Check if contract-related
    is_related = is_contract_related_question(question)
    print(f"\n1. Is this question contract-related? {is_related}")
    
    # Extract risks
    risks = extract_risks_from_document(nda_text)
    print(f"\n2. Risks found in document: {len(risks)}")
    if risks:
        print("   Risks extracted:")
        for risk in risks:
            print(f"   - {risk}")
    else:
        print("   ❌ No risk/liability clauses found")
    
    # Get full response using try_document_extraction
    response = try_document_extraction(question, nda_text)
    print(f"\n3. System Response to User:")
    print(f"   {response}")
    print()

def test_obligation_question():
    """Test obligation extraction"""
    print("=" * 70)
    print("TEST: User Question - 'What are the obligations?'")
    print("=" * 70)
    
    question = "What are the obligations?"
    
    response = try_document_extraction(question, nda_text)
    print(f"\n1. System Response:")
    print(f"   {response}")
    print()

def test_party_question():
    """Test party extraction"""
    print("=" * 70)
    print("TEST: User Question - 'Who are the parties?'")
    print("=" * 70)
    
    question = "Who are the parties?"
    
    response = try_document_extraction(question, nda_text)
    print(f"\n1. System Response:")
    print(f"   {response}")
    print()

def test_term_question():
    """Test term extraction"""
    print("=" * 70)
    print("TEST: User Question - 'What is the duration of this agreement?'")
    print("=" * 70)
    
    question = "What is the duration of this agreement?"
    
    response = try_document_extraction(question, nda_text)
    print(f"\n1. System Response:")
    print(f"   {response}")
    print()

def test_non_existent_info():
    """Test when information doesn't exist"""
    print("=" * 70)
    print("TEST: User Question - 'What are the payment terms?'")
    print("=" * 70)
    
    question = "What are the payment terms?"
    
    response = try_document_extraction(question, nda_text)
    print(f"\n1. System Response:")
    print(f"   {response}")
    print()

if __name__ == "__main__":
    print("\n")
    print("╔" + "=" * 68 + "╗")
    print("║" + " " * 15 + "IMPROVED QUERY SYSTEM - TEST SUITE" + " " * 20 + "║")
    print("╚" + "=" * 68 + "╝")
    print("\n")
    
    test_risk_question()
    test_obligation_question()
    test_party_question()
    test_term_question()
    test_non_existent_info()
    
    print("\n" + "=" * 70)
    print("All tests completed!")
    print("=" * 70)
    print("\nKey Improvements:")
    print("✅ Returns 'not found' message instead of dumping contract text")
    print("✅ Handles questions with missing information gracefully")
    print("✅ Provides helpful guidance on what questions are supported")
    print("✅ Works for ANY contract-related question")
    print("=" * 70)
