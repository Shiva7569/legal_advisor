import os
from langchain_google_genai import GoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from models.vector_store import VectorStore
from utils.extract_text import extract_text_from_file

# Set Google API key
os.environ["GOOGLE_API_KEY"] = "AIzaSyDhQsXoVq1ijCzEz8LzsE-AxeJydc7pRsU"

prompt_template = PromptTemplate.from_template("""
Use the following context to answer the question.

Context:
{context}

Question: {question}

Answer:
""")

llm = GoogleGenerativeAI(model="gemini-2.5-pro", temperature=0.2)

def answer_query(question, file_path):
    raw_text, error = extract_text_from_file(file_path)
    if error:
        return error

    if not raw_text.strip():
        return "Empty or unreadable document."

    # Build or load vector store
    vs = VectorStore()
    vs.build_index_from_text(raw_text)
    top_chunks = vs.search(question, top_k=3)

    if not top_chunks:
        return "No relevant content found in the document."

    context = "\n".join(top_chunks)
    final_prompt = prompt_template.format(context=context, question=question)

    try:
        response = llm.generate([final_prompt])
        if not response.generations or not response.generations[0]:
            return "LLM returned no response."

        answer = response.generations[0][0].text.strip()

        if not answer or "I don’t know" in answer or "cannot answer" in answer:
            return "Unrelated question."

        return answer

    except Exception as e:
        return f"LLM Error: {str(e)}"