from models import query_model

sample_text = '''
This Service Agreement is entered into between Alpha Inc. and Beta LLC.
Effective Date: January 1, 2025.
The Provider shall deliver services and the Client shall pay $5,000 within 30 days.
There is no explicit limitation of liability, no indemnification clause, and no governing law specified.
Termination: Either party may terminate with 30 days notice.
'''

q1 = 'Who are the parties in this contract?'
q2 = 'What are the risks present in the contract?'
q3 = 'When is the effective date?'
q4 = 'What are the termination provisions?'

print('Q1 ->', query_model.answer_query_from_text(q1, sample_text))
print('\nQ2 ->', query_model.answer_query_from_text(q2, sample_text))
print('\nQ3 ->', query_model.answer_query_from_text(q3, sample_text))
print('\nQ4 ->', query_model.answer_query_from_text(q4, sample_text))
