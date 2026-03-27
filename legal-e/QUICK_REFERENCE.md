# Quick Reference - Contract Query Examples

## ✅ Questions That Will Be Answered

### Party Questions
```
Q: "Who are the parties in this agreement?"
Q: "What are the parties involved?"
Q: "List all parties to the contract"
```

### Date Questions
```
Q: "What are the dates mentioned?"
Q: "When was this signed?"
Q: "What is the effective date?"
Q: "When does this agreement start?"
```

### Duration/Term Questions
```
Q: "How long is this agreement valid?"
Q: "What is the term of the contract?"
Q: "What is the duration?"
Q: "When does the contract expire?"
```

### Obligations Questions ⭐ NEW
```
Q: "What are the obligations?"
Q: "What must the parties do?"
Q: "What are the responsibilities?"
Q: "What does the company agree to?"
Q: "What are my obligations?"
```

### Risk/Liability Questions ⭐ NEW
```
Q: "Are there any risks in this contract?"
Q: "What are the liability limitations?"
Q: "What is not covered by this agreement?"
Q: "Are there any exclusions?"
Q: "What warranties are there?"
```

### Conditions Questions ⭐ NEW
```
Q: "What are the conditions in this contract?"
Q: "What provisions are there?"
Q: "What are the terms and conditions?"
Q: "What if something happens?"
```

### Termination Questions ⭐ NEW
```
Q: "How can this agreement be terminated?"
Q: "What are the termination clauses?"
Q: "When can this be ended?"
Q: "What happens if we terminate?"
```

---

## ❌ Questions That Will Be REJECTED

```
Q: "What is 2+2?"
Response: ❌ This question is not related to the contract.

Q: "Tell me a joke"
Response: ❌ This question is not related to the contract.

Q: "What is the weather today?"
Response: ❌ This question is not related to the contract.

Q: "Who is the president?"
Response: ❌ This question is not related to the contract.

Q: "How do I cook pasta?"
Response: ❌ This question is not related to the contract.
```

---

## 📊 System Response Examples

### Example 1: Obligations
```
Input: "What are the obligations of the receiving party?"

Output:
Obligations in the agreement:
- Maintain the confidentiality of the information
- Not disclose it to third parties without written consent
- Use it only for the stated purpose
- Protect the information with reasonable security measures
- Return or destroy all confidential information upon termination
```

### Example 2: Risks
```
Input: "Are there any risks or limitations?"

Output:
Risks and Liabilities in the agreement:
- In no event shall either party be liable for indirect damages
- Neither party shall be liable unless breach is material
```

### Example 3: Termination
```
Input: "How can I terminate this agreement?"

Output:
Termination Clauses:
- This Agreement may be terminated by either party with 30 days written notice
- Upon termination, all information must be returned within 14 days
```

### Example 4: Parties
```
Input: "Who are the parties?"

Output:
Parties included in the agreement:
- Ayesha Innovations Pvt. Ltd.
- John Doe (Independent Contractor)
```

---

## 🔍 How the System Works

1. **Question Validation**: System checks if question is contract-related
2. **Question Classification**: Determines what type of information is needed
3. **Document Search**: Scans contract for relevant sections
4. **Extraction**: Pulls exact information from document
5. **Formatting**: Presents answer in clear, readable format

---

## ✨ Key Features

✅ **Exact Answers** - Only returns information actually in the contract  
✅ **Context Aware** - Understands what each question is asking  
✅ **Contract Validation** - Rejects non-contract questions  
✅ **Multiple Formats** - Handles different question phrasings  
✅ **No Hallucinations** - Never makes up information  
✅ **Fallback Support** - Works even without AI services  
✅ **Clear Formatting** - Bullet points for easy reading  

---

## 🚀 Tips for Best Results

1. **Be Specific**: More specific questions get more accurate answers
   - ✅ "What are the obligations of the receiving party?"
   - ❌ "Tell me about the contract"

2. **Ask About Contract Elements**: Focus on actual contract parts
   - ✅ "What are the risks?"
   - ❌ "Is this a good contract?"

3. **Use Natural Language**: Phrase questions naturally
   - ✅ "How long is this agreement?"
   - ❌ "Duration?"

4. **Ask One Thing at a Time**: Single questions get better answers
   - ✅ "What are the parties?"
   - ❌ "What are the parties and what are their obligations?"

---

## 📝 Question Categories

### Type 1: Identification
- Parties, dates, contract type
- **Answer Style**: Listed items
- **Example**: "Who are the parties?"

### Type 2: Requirements
- Obligations, conditions, provisions
- **Answer Style**: Bullet points of requirements
- **Example**: "What must each party do?"

### Type 3: Risks & Protections
- Liabilities, warranties, exclusions
- **Answer Style**: Risk items listed
- **Example**: "What are we not liable for?"

### Type 4: Procedures
- Termination, amendments, dispute resolution
- **Answer Style**: Step-by-step procedures
- **Example**: "How do we end this agreement?"

### Type 5: Timing
- Dates, duration, timelines
- **Answer Style**: Dates and periods listed
- **Example**: "When does this start and end?"
