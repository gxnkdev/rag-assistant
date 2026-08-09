"""In-memory embedding store with cosine-similarity retrieval.

Uses a local sentence-transformers model, so no external API call (or cost)
is needed just to index and search documents.
"""

from dataclasses import dataclass, field

import numpy as np

_model = None


def _get_model():
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer

        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model


def embed(texts: list[str]) -> np.ndarray:
    model = _get_model()
    return np.array(model.encode(texts, normalize_embeddings=True))


@dataclass
class Chunk:
    id: int
    document_id: int
    document_name: str
    text: str


@dataclass
class VectorStore:
    chunks: list[Chunk] = field(default_factory=list)
    embeddings: np.ndarray | None = None
    _next_chunk_id: int = 0
    _next_document_id: int = 0

    def add_document(self, name: str, chunk_texts: list[str]) -> int:
        document_id = self._next_document_id
        self._next_document_id += 1

        new_chunks = []
        for text in chunk_texts:
            new_chunks.append(Chunk(self._next_chunk_id, document_id, name, text))
            self._next_chunk_id += 1

        if not new_chunks:
            return document_id

        new_embeddings = embed([c.text for c in new_chunks])
        self.chunks.extend(new_chunks)
        self.embeddings = (
            new_embeddings
            if self.embeddings is None
            else np.vstack([self.embeddings, new_embeddings])
        )
        return document_id

    def search(self, query: str, top_k: int = 4) -> list[tuple[Chunk, float]]:
        if not self.chunks or self.embeddings is None:
            return []

        query_embedding = embed([query])[0]
        scores = self.embeddings @ query_embedding
        top_indices = np.argsort(-scores)[:top_k]
        return [(self.chunks[i], float(scores[i])) for i in top_indices]

    def list_documents(self) -> list[dict]:
        seen: dict[int, dict] = {}
        for chunk in self.chunks:
            entry = seen.setdefault(
                chunk.document_id, {"id": chunk.document_id, "name": chunk.document_name, "chunks": 0}
            )
            entry["chunks"] += 1
        return list(seen.values())
