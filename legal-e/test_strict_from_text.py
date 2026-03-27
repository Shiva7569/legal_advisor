from models import query_model

sample_text = '''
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
"designated as confidential or reasonably should be understood as confidential by its nature."

3. No Limitation of Liability
There is no limitation of liability stated in this Agreement.

4. Termination
Either party may terminate this Agreement with 30 days written notice.
'''

questions = [
    "Who are the parties in this contract?",
    "What are the risks present in the contract?",
    "When is the effective date?",
    "What does the confidentiality clause say?",
    "Is there a limitation of liability in this contract?",
    "How can the agreement be terminated?",
    "Does this contract mention governing law?",
    "What happens on breach?",
    "Is there an indemnity clause?",
]

for q in questions:
    print('Q:', q)
    ans = query_model.strict_rag_chat_from_text(q, sample_text, top_k=3, threshold=0.05)
    print('A:', ans)
    print('-' * 60)
