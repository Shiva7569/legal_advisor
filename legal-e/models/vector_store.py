import pickle
import re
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
        self.embeddings = None
        if FAISS_AVAILABLE:
            self.embedding_model = SentenceTransformer('all-mpnet-base-v2')
        else:
            self.embedding_model = None

    @staticmethod
    def _normalize_space(text: str) -> str:
        return re.sub(r"\s+", " ", text or "").strip()

    @staticmethod
    def _tokenize(text: str) -> List[str]:
        stopwords = {
            "the", "a", "an", "and", "or", "to", "of", "in", "on", "at", "for", "with", "by", "from",
            "is", "are", "was", "were", "be", "been", "being", "this", "that", "these", "those", "it",
            "as", "if", "then", "than", "about", "into", "over", "under", "between", "during", "after",
            "before", "what", "which", "who", "whom", "whose", "when", "where", "why", "how", "can", "could",
            "would", "should", "do", "does", "did", "have", "has", "had", "will", "shall", "may", "might",
            "please", "tell", "explain", "me"
        }
        return [
            t for t in re.findall(r"[a-zA-Z0-9]+", (text or "").lower())
            if len(t) > 2 and t not in stopwords
        ]

    def _expand_query(self, query: str) -> str:
        q = (query or "").lower()
        additions = []

        synonym_groups = {
            "terminate": ["termination", "end", "cancel", "breach"],
            "confidential": ["confidentiality", "non-disclosure", "nda", "secret"],
            "liability": ["indemnity", "damages", "responsibility"],
            "payment": ["fee", "consideration", "amount", "charges", "invoice"],
            "dispute": ["arbitration", "jurisdiction", "courts", "resolution"],
            "obligation": ["duty", "responsibility", "must", "shall"],
            "effective": ["commencement", "start", "start date"],
            "duration": ["term", "period", "expiry", "expiration"],
        }

        for key, values in synonym_groups.items():
            if key in q or any(v in q for v in values):
                additions.extend([key] + values)

        expanded = self._normalize_space(f"{query} {' '.join(additions)}")
        return expanded

    def build_index_from_text(self, text: str):
        if FAISS_AVAILABLE and RecursiveCharacterTextSplitter is not None:
            # Legal clauses are often long; larger chunks preserve clause boundaries.
            splitter = RecursiveCharacterTextSplitter(
                chunk_size=900,
                chunk_overlap=220,
                separators=["\n\n", "\n", ". ", "; ", ", ", " "]
            )
            self.chunks = splitter.split_text(text)

            embeddings = self.embedding_model.encode(self.chunks, show_progress_bar=False).astype("float32")
            self.embeddings = embeddings
            dimension = embeddings.shape[1]
            self.index = faiss.IndexFlatL2(dimension)
            self.index.add(embeddings)

            # Save index and chunks
            faiss.write_index(self.index, self.index_path)
            with open(self.chunk_path, "wb") as f:
                pickle.dump(self.chunks, f)
        else:
            # Simple fallback: split text into paragraphs
            paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
            if not paragraphs:
                # Fallback: split by fixed window
                paragraphs = [text[i:i+2400] for i in range(0, len(text), 1800)]
            self.chunks = paragraphs
            # If embedding model available, compute embeddings for fallback chunks too
            if self.embedding_model is not None and len(self.chunks) > 0:
                try:
                    emb = self.embedding_model.encode(self.chunks, show_progress_bar=False).astype("float32")
                    self.embeddings = emb
                except Exception:
                    self.embeddings = None

    def load_index(self):
        if FAISS_AVAILABLE and faiss is not None:
            self.index = faiss.read_index(self.index_path)
            with open(self.chunk_path, "rb") as f:
                self.chunks = pickle.load(f)
        else:
            with open(self.chunk_path, "rb") as f:
                self.chunks = pickle.load(f)

    def search_with_scores(self, query: str, top_k: int = 3):
        """Return top_k (chunk, score) pairs. Score is cosine similarity (0..1) when
        embeddings are available; otherwise a simple token-overlap score (0..1)."""
        results = []
        if self.embedding_model is not None and self.embeddings is not None:
            try:
                q_embed = self.embedding_model.encode([query], show_progress_bar=False).astype("float32")[0]
                # compute cosine similarities
                import numpy as _np
                emb = self.embeddings
                # normalize
                q_norm = q_embed / (_np.linalg.norm(q_embed) + 1e-12)
                emb_norm = emb / (_np.linalg.norm(emb, axis=1, keepdims=True) + 1e-12)
                sims = (_np.dot(emb_norm, q_norm)).tolist()
                scored = list(zip(sims, self.chunks))
                scored.sort(reverse=True, key=lambda x: x[0])
                for sim, chunk in scored[:top_k]:
                    results.append((chunk, float(sim)))
                return results
            except Exception:
                pass

        # Fallback token-overlap scoring (improved tokenization)
        q_tokens = set(self._tokenize(query))
        scored = []
        for c in self.chunks:
            toks = set(self._tokenize(c))
            overlap = len(q_tokens & toks)
            # normalize by average size
            score = overlap / max(1, (len(q_tokens) + len(toks)) / 2)
            scored.append((score, c))
        scored.sort(reverse=True, key=lambda x: x[0])
        for score, chunk in scored[:top_k]:
            results.append((chunk, float(score)))
        return results

    def hybrid_search_with_scores(self, query: str, top_k: int = 5):
        """Hybrid ranking = semantic score + lexical score + phrase bonus."""
        expanded_query = self._expand_query(query)
        q_tokens = set(self._tokenize(expanded_query))

        if not self.chunks:
            return []

        semantic_map = {}
        if self.embedding_model is not None and self.embeddings is not None:
            try:
                q_embed = self.embedding_model.encode([expanded_query], show_progress_bar=False).astype("float32")[0]
                import numpy as _np
                emb = self.embeddings
                q_norm = q_embed / (_np.linalg.norm(q_embed) + 1e-12)
                emb_norm = emb / (_np.linalg.norm(emb, axis=1, keepdims=True) + 1e-12)
                sims = (_np.dot(emb_norm, q_norm)).tolist()
                semantic_map = {i: float(s) for i, s in enumerate(sims)}
            except Exception:
                semantic_map = {}

        scored = []
        query_lower = expanded_query.lower()
        for i, chunk in enumerate(self.chunks):
            c_tokens = set(self._tokenize(chunk))
            lexical = len(q_tokens & c_tokens) / max(1, len(q_tokens))
            semantic = semantic_map.get(i, 0.0)
            phrase_bonus = 0.08 if query_lower and query_lower[:40] in chunk.lower() else 0.0
            score = (0.65 * semantic) + (0.35 * lexical) + phrase_bonus
            scored.append((score, chunk))

        scored.sort(reverse=True, key=lambda x: x[0])
        return scored[:top_k]

    def search(self, query: str, top_k: int = 3) -> List[str]:
        ranked = self.hybrid_search_with_scores(query, top_k=top_k)
        return [chunk for _, chunk in ranked]