import os

from anthropic import Anthropic

from app.store import Chunk, VectorStore

MODEL = "claude-sonnet-4-5"

SYSTEM_PROMPT = (
    "You are a helpful assistant that answers questions using only the "
    "provided document excerpts. If the excerpts don't contain the answer, "
    "say you don't know rather than guessing. Cite which excerpt(s) you "
    "used by their number, e.g. [1]."
)

_client: Anthropic | None = None


def _get_client() -> Anthropic:
    global _client
    if _client is None:
        _client = Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    return _client


def _build_prompt(question: str, chunks: list[Chunk]) -> str:
    excerpts = "\n\n".join(
        f"[{i + 1}] (from {chunk.document_name})\n{chunk.text}"
        for i, chunk in enumerate(chunks)
    )
    return f"Document excerpts:\n\n{excerpts}\n\nQuestion: {question}"


def answer_question(store: VectorStore, question: str, top_k: int = 4) -> dict:
    results = store.search(question, top_k=top_k)
    if not results:
        return {
            "answer": "No documents have been uploaded yet, so I have nothing to search.",
            "sources": [],
        }

    chunks = [chunk for chunk, _score in results]
    prompt = _build_prompt(question, chunks)

    response = _get_client().messages.create(
        model=MODEL,
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}],
    )

    answer_text = "".join(
        block.text for block in response.content if block.type == "text"
    )

    return {
        "answer": answer_text,
        "sources": [
            {"document": chunk.document_name, "excerpt": chunk.text[:200]}
            for chunk in chunks
        ],
    }
