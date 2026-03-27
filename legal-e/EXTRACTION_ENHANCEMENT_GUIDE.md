# Contract Query Enhancement - Exact Answer Extraction

## Overview
The legal advisor application has been enhanced to provide **exact, document-specific answers** rather than generic responses. When users ask questions about uploaded contracts (NDAs, agreements, etc.), the system now extracts precise information directly from the document.

## Key Improvements

### 1. **Party Extraction** (`extract_parties_from_document`)
- Scans the contract header section for party declarations
- Looks for patterns like:
  - `Disclosing Party:` 
  - `Receiving Party:`
  - `Employer:`
  - `Employee:`
  - `Vendor:` / `Client:`
- Returns only parties actually present in the contract

**Example:**
```
Question: "What are the parties involved in this agreement?"
Contract: "Disclosing Party: Ayesha Innovations Pvt. Ltd.
          Receiving Party: John Doe (Independent Contractor)"
          
Answer: Parties included in the agreement:
        - Ayesha Innovations Pvt. Ltd.
        - John Doe (Independent Contractor)
```

### 2. **Date Extraction** (`extract_dates_from_document`)
- Identifies all dates mentioned in the contract
- Supports multiple date formats:
  - `12/31/2025` (MM/DD/YYYY)
  - `July 31, 2025` (Month DD, YYYY)
- Returns only dates actually found in the document

**Example:**
```
Question: "What are the dates in the contract?"
Answer: Dates in the agreement:
        - July 31, 2025
```

### 3. **Term/Duration Extraction** (`extract_term_duration`)
- Extracts agreement duration and term information
- Looks for patterns mentioning years, months, days, weeks
- Provides exact duration as stated in the contract

**Example:**
```
Question: "What is the duration of this agreement?"
Answer: Agreement Duration:
        - two (2) years from the date of disclosure
```

### 4. **Enhanced Answer Processing** (`extract_specific_info`)
- Intelligently routes questions to appropriate extraction functions
- Uses the full document text to ensure accuracy
- Returns only the requested information
- Avoids full paragraph dumps

## Implementation Details

### Modified Files
1. **`models/query_model.py`** - Enhanced with specialized extraction functions
   - Added `extract_parties_from_document()`
   - Added `extract_dates_from_document()`
   - Added `extract_term_duration()`
   - Updated `extract_specific_info()` to pass document text
   - Updated `answer_query()` to use document-based extraction

### How It Works

#### Step 1: Document Processing
```python
# Extract text from uploaded contract
raw_text = extract_text_from_file(file_path)

# Build vector index for semantic search
vs = VectorStore()
vs.build_index_from_text(raw_text)
```

#### Step 2: Question Analysis
```python
# Determine what type of information is being requested
question = "What are the parties included?"
q_lower = question.lower()

if "party" in q_lower:
    # Route to party extraction
    parties = extract_parties_from_document(raw_text)
```

#### Step 3: Exact Answer Generation
```python
# Return only the specific information requested
if parties:
    return "Parties included in the agreement:\n" + 
           "\n".join(f"- {p}" for p in parties)
```

## Usage

### For Web Interface
Upload a contract/NDA and ask questions:

1. **Party Questions:**
   - "What are the parties?"
   - "Who are the parties involved?"
   - "List the parties to this agreement"

2. **Date Questions:**
   - "What are the dates in this contract?"
   - "When was this agreement signed?"
   - "What is the effective date?"

3. **Duration Questions:**
   - "What is the term of this agreement?"
   - "How long is this agreement valid?"
   - "What is the duration?"

### Running the Test
```bash
# Run the test suite to verify extraction accuracy
python test_nda_extraction.py
```

## Example Output for Your NDA

**Contract Content:**
```
NON-DISCLOSURE AGREEMENT (NDA)
Disclosing Party: Ayesha Innovations Pvt. Ltd.
Receiving Party: John Doe (Independent Contractor)
...
4. Term
This Agreement will remain in effect for two (2) years from the date of disclosure.
```

**User Queries and Responses:**

| Question | Answer |
|----------|--------|
| "What are the parties?" | Parties included in the agreement:<br>- Ayesha Innovations Pvt. Ltd.<br>- John Doe (Independent Contractor) |
| "What are the dates?" | Dates in the agreement:<br>- July 31, 2025 |
| "What is the duration?" | Agreement Duration:<br>- two (2) years from the date of disclosure |

## Advantages

✅ **Accuracy**: Extracts exact information from the document  
✅ **No Hallucinations**: Returns "Not found" instead of making up information  
✅ **Context-Aware**: Different extraction methods for different question types  
✅ **Efficient**: Uses pattern matching first, then falls back to LLM if needed  
✅ **User-Friendly**: Clear, formatted responses  
✅ **Fallback Support**: Works even if AI/LLM is unavailable  

## Future Enhancements

1. Add extraction for obligations and responsibilities
2. Extract consideration/payment terms
3. Extract termination clauses
4. Extract dispute resolution methods
5. Build entity recognition for specific legal terms
6. Add signature block extraction
7. Support for multiple contract types (employment, service, etc.)
