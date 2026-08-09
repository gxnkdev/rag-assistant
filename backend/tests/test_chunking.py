import pytest

from app.chunking import chunk_text


def test_empty_text_returns_no_chunks():
    assert chunk_text("") == []
    assert chunk_text("   ") == []


def test_short_text_returns_single_chunk():
    chunks = chunk_text("hello world", chunk_size=800, overlap=150)
    assert chunks == ["hello world"]


def test_long_text_is_split_with_overlap():
    text = "a" * 2000
    chunks = chunk_text(text, chunk_size=800, overlap=150)

    assert len(chunks) > 1
    assert all(len(c) <= 800 for c in chunks)
    # consecutive chunks should overlap
    assert text[650:800] in chunks[0]


def test_overlap_must_be_smaller_than_chunk_size():
    with pytest.raises(ValueError):
        chunk_text("some text", chunk_size=100, overlap=100)
