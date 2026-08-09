from unittest.mock import MagicMock, patch

from app.rag import answer_question
from app.store import VectorStore


def _fake_anthropic_response(text: str):
    block = MagicMock()
    block.type = "text"
    block.text = text
    response = MagicMock()
    response.content = [block]
    return response


def test_answer_question_with_no_documents_skips_llm_call():
    store = VectorStore()
    result = answer_question(store, "What is this about?")

    assert "no documents" in result["answer"].lower()
    assert result["sources"] == []


@patch("app.rag._get_client")
def test_answer_question_uses_retrieved_chunks(mock_get_client):
    mock_client = MagicMock()
    mock_client.messages.create.return_value = _fake_anthropic_response(
        "The cat sat on the mat. [1]"
    )
    mock_get_client.return_value = mock_client

    store = VectorStore()
    store.add_document("animals.txt", ["The cat sat on the mat and purred."])

    result = answer_question(store, "What did the cat do?")

    assert result["answer"] == "The cat sat on the mat. [1]"
    assert len(result["sources"]) == 1
    assert result["sources"][0]["document"] == "animals.txt"

    # Ensure retrieved chunk text was actually sent to the model
    call_args = mock_client.messages.create.call_args
    prompt = call_args.kwargs["messages"][0]["content"]
    assert "cat" in prompt.lower()
