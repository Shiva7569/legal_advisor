import os
from models.vector_store import VectorStore
from utils.extract_text import extract_text_from_file

# Try to import GoogleGenerativeAI; if unavailable, use a simple fallback LLM
try:
    from langchain_google_genai import GoogleGenerativeAI
    from langchain_core.prompts import PromptTemplate
    os.environ.setdefault("GOOGLE_API_KEY", "")
    prompt_template = PromptTemplate.from_template("""
Use the following context to answer the question.

Context:
{context}

Question: {question}

Answer:
""")
    llm = GoogleGenerativeAI(model="gemini-1.5-flash-latest", temperature=0.2)
    use_remote_llm = True
except Exception:
    llm = None
    prompt_template = None
    use_remote_llm = False


def answer_query(question, file_path):
    raw_text, error = extract_text_from_file(file_path)
    if error:
        return error

    if not raw_text.strip():
        return "⚠️ Empty or unreadable document."

    # Build or load a lightweight vector store
    vs = VectorStore()
    try:
        vs.build_index_from_text(raw_text)
    except Exception:
        # If faiss/sentence-transformers missing, VectorStore provides fallback
        vs.chunks = [raw_text[:2000]]

    top_chunks = vs.search(question, top_k=3)

    if not top_chunks:
        return "⚠️ No relevant content found in the document."

    context = "\n".join(top_chunks)

    # If remote LLM available, use it; otherwise return a simple heuristic answer
    if use_remote_llm and llm is not None and prompt_template is not None:
        final_prompt = prompt_template.format(context=context, question=question)
        try:
            response = llm.invoke(final_prompt)
            if "I don’t know" in response or "cannot answer" in response:
                return "Unrelated question."
            return response.strip()
        except Exception as e:
            return f"⚠️ LLM Error: {str(e)}"
    else:
        # Simple fallback: return the chunk that contains the most words from the question
        q_words = set(question.lower().split())
        best = None
        best_score = -1
        for chunk in top_chunks:
            score = sum(1 for w in chunk.lower().split() if w in q_words)
            if score > best_score:
                best_score = score
                best = chunk
        return ("[Fallback answer based on document text]\n" + (best[:800] if best else "No match."))
