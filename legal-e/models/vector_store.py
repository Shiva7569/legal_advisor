import pickle
from typing import List

# Fallback vector store using simple sentence-transformer + faiss if available,
# otherwise use a pure-python substring scoring fallback so the app runs without heavy deps.
try:
    import faiss
    import numpy as np
    from sentence_transformers import SentenceTransformer
    from langchain.text_splitter import RecursiveCharacterTextSplitter
    FAISS_AVAILABLE = True
except Exception:
    faiss = None
    np = None
    SentenceTransformer = None
    RecursiveCharacterTextSplitter = None
    FAISS_AVAILABLE = False


class VectorStore:
    def __init__(self, index_path: str = "faiss_index.idx", chunk_path: str = "chunks.pkl"):
        self.index_path = index_path
        self.chunk_path = chunk_path
        self.chunks: List[str] = []
        self.index = None
        if FAISS_AVAILABLE:
            self.embedding_model = SentenceTransformer('all-mpnet-base-v2')
        else:
            self.embedding_model = None

    def build_index_from_text(self, text: str):
        if FAISS_AVAILABLE and RecursiveCharacterTextSplitter is not None:
            splitter = RecursiveCharacterTextSplitter(chunk_size=200, chunk_overlap=50)
            self.chunks = splitter.split_text(text)

            embeddings = self.embedding_model.encode(self.chunks, show_progress_bar=False).astype("float32")
            dimension = embeddings.shape[1]
            self.index = faiss.IndexFlatL2(dimension)
            self.index.add(embeddings)

            # Save index and chunks
            faiss.write_index(self.index, self.index_path)
            with open(self.chunk_path, "wb") as f:
                pickle.dump(self.chunks, f)
        else:
            # Simple fallback: split text into paragraphs of ~2000 chars
            paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
            if not paragraphs:
                # last resort: split by fixed window
                paragraphs = [text[i:i+2000] for i in range(0, len(text), 2000)]
            self.chunks = paragraphs

    def load_index(self):
        if FAISS_AVAILABLE and faiss is not None:
            self.index = faiss.read_index(self.index_path)
            with open(self.chunk_path, "rb") as f:
                self.chunks = pickle.load(f)
        else:
            with open(self.chunk_path, "rb") as f:
                self.chunks = pickle.load(f)

    def search(self, query: str, top_k: int = 3) -> List[str]:
        if FAISS_AVAILABLE and self.index is not None and self.embedding_model is not None:
            q_embed = self.embedding_model.encode([query]).astype("float32")
            D, I = self.index.search(q_embed, top_k)
            return [self.chunks[i] for i in I[0]]
        else:
            # Pure-Python fallback: rank chunks by common token overlap
            q_tokens = set(query.lower().split())
            scored = []
            for c in self.chunks:
                toks = set(c.lower().split())
                score = len(q_tokens & toks)
                scored.append((score, c))
            scored.sort(reverse=True, key=lambda x: x[0])
            return [c for _, c in scored[:top_k]]
