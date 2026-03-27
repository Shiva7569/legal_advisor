# Enhanced Contract Query System - Complete Guide

## Overview
The legal advisor application now provides **exact, context-aware answers** for ANY contract-related question. The system intelligently detects if questions are related to contracts and extracts precise information from the uploaded document.

## Key Features

### 1. **Contract-Related Question Detection** 
The system validates whether a question is contract-related before processing:

**Contract-Related Questions (✅ Accepted):**
- "What are the parties?"
- "Are there any risks in this contract?"
- "What are the obligations?"
- "What is the duration?"
- "Tell me about the termination clauses"
- "What are the conditions?"

**Non-Related Questions (❌ Rejected):**
- "What is 2+2?"
- "Tell me a joke"
- "What is the weather today?"
- "Who is the president?"

**Response for Non-Related Questions:**
```
❌ This question is not related to the contract. 
   Please ask questions about the uploaded contract document.
```

### 2. **Parties Extraction**
Identifies all parties involved in the agreement

**Example:**
```
Question: "What are the parties involved?"
Answer: Parties included in the agreement:
        - Ayesha Innovations Pvt. Ltd.
        - John Doe (Independent Contractor)
```

### 3. **Dates Extraction**
Finds all important dates mentioned in the contract

**Example:**
```
Question: "What are the dates in the contract?"
Answer: Dates in the agreement:
        - July 31, 2025
```

### 4. **Duration/Term Extraction**
Extracts agreement duration and validity period

**Example:**
```
Question: "How long is the agreement valid?"
Answer: Agreement Duration:
        - two (2) years from the date of disclosure
```

### 5. **Obligations Extraction** ⭐ NEW
Identifies all obligations and responsibilities in the contract

**Keywords Detected:**
- "obligations"
- "responsibilities"
- "agrees to"
- Bullet points under obligations sections

**Example:**
```
Question: "What are the obligations present in the contract?"
Answer: Obligations in the agreement:
        - Maintain the confidentiality of the information
        - Not disclose it to third parties without written consent
        - Use it only for the stated purpose
        - Protect the information with reasonable security measures
        - Return or destroy all confidential information upon termination
```

### 6. **Risks & Liabilities Extraction** ⭐ NEW
Detects risks, limitations, and liability clauses

**Keywords Detected:**
- "risk"
- "liability"
- "limitation"
- "indemnification"
- "warranty"
- "exclusion"

**Example:**
```
Question: "Are there any risks in this contract?"
Answer: Risks and Liabilities in the agreement:
        - In no event shall either party be liable for any indirect damages
        - Neither party shall be liable unless the breach is material
```

### 7. **Conditions & Provisions Extraction** ⭐ NEW
Identifies conditions and specific provisions

**Example:**
```
Question: "What are the conditions in the contract?"
Answer: Conditions and Provisions in the agreement:
        - Maintain the confidentiality of the information
        - Not disclose it to third parties without written consent
```

### 8. **Termination Clauses Extraction** ⭐ NEW
Extracts termination procedures and timelines

**Example:**
```
Question: "How can this agreement be terminated?"
Answer: Termination Clauses:
        - This Agreement may be terminated by either party with thirty days notice
        - Upon termination, all information must be returned within fourteen days
```

## Implementation Details

### Modified File: `models/query_model.py`

#### New Functions:

1. **`is_contract_related_question(question)`**
   - Validates if question is contract-related
   - Checks for contract keywords
   - Returns: `True` or `False`

2. **`extract_obligations_from_document(text)`**
   - Scans for obligation sections
   - Extracts "agrees to" statements
   - Identifies "shall" statements
   - Returns: List of obligations

3. **`extract_risks_from_document(text)`**
   - Finds liability limitations
   - Identifies risk statements
   - Extracts warranties and exclusions
   - Returns: List of risks

4. **`extract_conditions_from_document(text)`**
   - Extracts condition sections
   - Finds conditional "if" statements
   - Returns: List of conditions

5. **`extract_termination_from_document(text)`**
   - Finds termination sections
   - Extracts termination procedures
   - Returns: List of termination clauses

#### Updated Functions:

- **`extract_specific_info()`** - Now routes to all extraction functions
- **`answer_query()`** - Now validates contract-related questions first

### Supported Question Types

| Question Type | Keywords | Extraction Function |
|---------------|----------|-------------------|
| Parties | party, parties | `extract_parties_from_document()` |
| Dates | date, effective, signed | `extract_dates_from_document()` |
| Duration | term, duration, period | `extract_term_duration()` |
| Obligations | obligation, responsibility, agree | `extract_obligations_from_document()` |
| Risks | risk, liability, liable, limitation | `extract_risks_from_document()` |
| Conditions | condition, provision | `extract_conditions_from_document()` |
| Termination | termination, terminate, end | `extract_termination_from_document()` |

## Usage Examples

### Example 1: Question About Obligations
```
User Question: "What are the obligations of the receiving party?"

System Response:
Obligations in the agreement:
- Maintain the confidentiality of the information
- Not disclose it to third parties without written consent
- Use it only for the stated purpose
- Protect the information with reasonable security measures
- Return or destroy all confidential information upon termination
```

### Example 2: Question About Risks
```
User Question: "Are there any risks or limitations in this contract?"

System Response:
Risks and Liabilities in the agreement:
- In no event shall either party be liable for indirect damages
- Neither party shall be liable unless breach is material and substantial
```

### Example 3: Non-Contract Question
```
User Question: "What is the weather today?"

System Response:
❌ This question is not related to the contract. 
   Please ask questions about the uploaded contract document.
```

### Example 4: Complex Question About Termination
```
User Question: "How can I terminate this agreement?"

System Response:
Termination Clauses:
- This Agreement may be terminated by either party with 30 days written notice
- Upon termination, all confidential information must be returned within 14 days
```

## Testing

Run the comprehensive test suite:
```bash
python test_nda_extraction.py
```

This will test:
1. Party extraction
2. Date extraction
3. Term extraction
4. Obligations extraction ⭐ NEW
5. Risks extraction ⭐ NEW
6. Conditions extraction ⭐ NEW
7. Termination extraction ⭐ NEW
8. Contract-related question detection ⭐ NEW
9. Complex query processing ⭐ NEW

## How It Works

### Processing Pipeline:

```
User Question
     ↓
Is it Contract-Related? 
  ↙ NO                ↘ YES
❌ Reject           Extract from Document
                            ↓
                   Question Type Detection
                   (Parties/Risks/Obligations/etc)
                            ↓
                   Route to Appropriate 
                   Extraction Function
                            ↓
                   Search Document for 
                   Relevant Information
                            ↓
                   Format and Return
                   Exact Answer
```

## Features

✅ **Contract Validation** - Only answers contract-related questions  
✅ **Multi-Type Extraction** - Handles 8+ different question types  
✅ **Exact Answers** - Returns only relevant information from document  
✅ **Smart Fallback** - Works even without AI/LLM  
✅ **Error Handling** - Clear messages for unsupported questions  
✅ **Document-Specific** - Returns what's actually in the contract, not generic info  
✅ **Formatted Output** - Clear, readable bullet-point responses  

## Future Enhancements

1. Extract payment/consideration terms
2. Extract amendment procedures
3. Extract dispute resolution methods
4. Extract jurisdiction/governing law
5. Extract confidentiality durations
6. Extract renewal/auto-renewal clauses
7. Support for multi-contract analysis
8. Extract signature requirements
