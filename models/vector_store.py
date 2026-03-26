try:
    import faiss
except Exception as e:
    faiss = None
    _faiss_import_error = str(e)
else:
    _faiss_import_error = None

try:
    import numpy as np
except Exception as e:
    np = None
    _numpy_import_error = str(e)
else:
    _numpy_import_error = None

import pickle
import os

try:
    from langchain.text_splitter import RecursiveCharacterTextSplitter
except Exception as e:
    RecursiveCharacterTextSplitter = None
    _text_splitter_import_error = str(e)
else:
    _text_splitter_import_error = None

try:
    from sentence_transformers import SentenceTransformer
except Exception as e:
    SentenceTransformer = None
    _sentence_transformer_import_error = str(e)
else:
    _sentence_transformer_import_error = None

class VectorStore:
    def __init__(self, index_path="faiss_index.idx", chunk_path="chunks.pkl"):
        self.index_path = index_path
        self.chunk_path = chunk_path
        self.embedding_model = None
        self.embedding_init_error = _sentence_transformer_import_error
        if SentenceTransformer is not None:
            try:
                self.embedding_model = SentenceTransformer('all-mpnet-base-v2')
            except Exception as e:
                self.embedding_init_error = str(e)
        self.index = None
        self.chunks = []

    def _ensure_embedding_model(self):
        if faiss is None:
            raise RuntimeError(f"FAISS is unavailable. Details: {_faiss_import_error}")
        if np is None:
            raise RuntimeError(f"NumPy is unavailable. Details: {_numpy_import_error}")
        if RecursiveCharacterTextSplitter is None:
            raise RuntimeError(
                "LangChain text splitter is unavailable. "
                f"Details: {_text_splitter_import_error}"
            )
        if self.embedding_model is None:
            raise RuntimeError(
                "Sentence transformer backend unavailable. "
                f"Details: {self.embedding_init_error}"
            )

    def build_index_from_text(self, text):
        self._ensure_embedding_model()
        # Only build if index does not exist
        if os.path.exists(self.index_path) and os.path.exists(self.chunk_path):
            self.load_index()
            return

        splitter = RecursiveCharacterTextSplitter(chunk_size=200, chunk_overlap=50)
        self.chunks = splitter.split_text(text)

        embeddings = self.embedding_model.encode(self.chunks, show_progress_bar=True).astype("float32")
        dimension = embeddings.shape[1]
        self.index = faiss.IndexFlatL2(dimension)
        self.index.add(embeddings)

        # Save index and chunks
        faiss.write_index(self.index, self.index_path)
        with open(self.chunk_path, "wb") as f:
            pickle.dump(self.chunks, f)

    def load_index(self):
        self.index = faiss.read_index(self.index_path)
        with open(self.chunk_path, "rb") as f:
            self.chunks = pickle.load(f)

    def search(self, query, top_k=3):
        self._ensure_embedding_model()
        if self.index is None or not self.chunks:
            self.load_index()
        q_embed = self.embedding_model.encode([query]).astype("float32")
        D, I = self.index.search(q_embed, top_k)
        return [self.chunks[i] for i in I[0]]
